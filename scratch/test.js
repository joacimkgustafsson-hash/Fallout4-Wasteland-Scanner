
let voiceAlertsEnabled = false; // Muted by default so no unexpected screaming!
let chimeOnlyEnabled = false;
let voiceVolume = 0.30; // 30% volume default (gentle, not loud/screechy)
let audioCtx = null;
let lastSeenEventId = null;

try {
  const savedVoice = localStorage.getItem('pipboy_voice_alerts');
  if (savedVoice !== null) {
    voiceAlertsEnabled = (savedVoice === '1');
  }
  const savedChimeOnly = localStorage.getItem('pipboy_chime_only');
  if (savedChimeOnly !== null) {
    chimeOnlyEnabled = (savedChimeOnly === '1');
  }
  const savedVol = localStorage.getItem('pipboy_voice_volume');
  if (savedVol !== null) {
    voiceVolume = parseFloat(savedVol) || 0.30;
  }
} catch (e) {}

let audioArmed = voiceAlertsEnabled;
let appData = null;
let currentFilter = 'uncollected';
let wakeLock = null;
let selectedMapLocId = null;

// Map Canvas state
const mapImg = new Image();
mapImg.src = '/worldmap.png';
let mapLoaded = false;
mapImg.onload = () => { mapLoaded = true; drawPipboyMap(); };

let allMarkersData = [];
let showAll314Markers = true;
let showPAMarkers = true;
let showUnmarkedSecrets = true;

function toggleUnmarkedSecrets() {
  showUnmarkedSecrets = !showUnmarkedSecrets;
  const btn = document.getElementById('btnUnmarkedSecrets');
  if (btn) {
    const count = appData?.unmarked_secrets ? appData.unmarked_secrets.length : 14;
    btn.className = showUnmarkedSecrets ? 'armed' : '';
    btn.innerText = showUnmarkedSecrets ? `👁️ Unmarked Secrets (${count}): ON` : `👁️ Unmarked Secrets (${count}): OFF`;
  }
  drawPipboyMap();
}
let showAllSettlements = false;
let showLocalMapOverlays = true;
let outdoorMapTiles = new Map();

function toggleLocalMapOverlays() {
  showLocalMapOverlays = !showLocalMapOverlays;
  const btn = document.getElementById('btnLocalOverlays');
  if (btn) {
    btn.className = showLocalMapOverlays ? 'armed' : '';
    btn.innerText = `🔍 Local Automap Overlays: ${showLocalMapOverlays ? 'ON' : 'OFF'}`;
  }
  drawPipboyMap();
}

function loadCommonwealthOutdoorTiles() {
  fetch('/api/local_map/tiles/Commonwealth')
    .then(r => r.json())
    .then(d => {
      if (d && d.tiles) {
        for (const t of d.tiles) {
          if (!outdoorMapTiles.has(t.id)) {
            const img = new Image();
            img.onload = () => { drawPipboyMap(); };
            img.src = '/api/local_map/tile/Commonwealth/' + t.id;
            outdoorMapTiles.set(t.id, { ...t, img });
          }
        }
      }
    }).catch(() => {});
}
loadCommonwealthOutdoorTiles();
fetch('/api/markers').then(r => r.json()).then(d => { allMarkersData = d.markers || []; drawPipboyMap(); }).catch(() => {});

// Calibrated Commonwealth World Map projection for worldmap.png (2048x2048 px)
// Grounded against live game engine landmarks: Sanctuary, Concord, Natick Banks, Boston Common, Bunker Hill, Castle
const WORLD_MIN_X = -142628.0;
const WORLD_MAX_Y = 110125.0;
const WORLD_SPAN_X = 253618.0;
const WORLD_SPAN_Y = 247993.0;
const WORLD_SPAN = 253618.0;

let currentMapMode = 'world'; // 'world' or 'local'
let autoDoorSwitch = true;
let userManuallySelectedLocal = false;
let activeFloorplanLevel = 0;

let mapZoom = 2.6;
let mapCenterU = 0.35;
let mapCenterV = 0.08;
let hasCenteredInitially = false;
let isDraggingMap = false;
let dragStartX = 0, dragStartY = 0;
let dragMoved = false;

function setMapMode(mode) {
  currentMapMode = mode;
  const isWorld = (mode === 'world');
  const btnWorld = document.getElementById('btnModeWorld');
  const btnLocal = document.getElementById('btnModeLocal');
  if (btnWorld) btnWorld.className = isWorld ? 'map-mode-btn armed' : 'map-mode-btn';
  if (btnLocal) btnLocal.className = !isWorld ? 'map-mode-btn armed' : 'map-mode-btn';
  const wrapWorld = document.getElementById('worldMapWrap');
  const wrapLocal = document.getElementById('localMapWrap');
  if (wrapWorld) wrapWorld.style.display = isWorld ? 'block' : 'none';
  if (wrapLocal) wrapLocal.style.display = !isWorld ? 'block' : 'none';
  const leg = document.getElementById('worldMapLegend');
  if (leg) leg.style.display = isWorld ? 'flex' : 'none';
  const wc = document.getElementById('worldMapControls');
  if (wc) wc.style.display = isWorld ? 'flex' : 'none';
  const lc = document.getElementById('localMapControls');
  if (lc) lc.style.display = !isWorld ? 'flex' : 'none';
  const title = document.getElementById('mapMainTitle');
  if (title) title.innerText = isWorld ? '🗺️ COMMONWEALTH PIP-BOY MAP & LIVE RADAR' : '🏢 LOCAL MAP & ARCHITECTURAL BLUEPRINT';

  if (isWorld) {
    userManuallySelectedLocal = false;
    drawPipboyMap();
  } else {
    renderLocalInteriorMap();
    setTimeout(() => {
      if (automapTiles.size > 0 && (!automapInitialFitted || (automapCenterWx === 0 && automapCenterWy === 0))) {
        fitAllAutomapTiles();
      } else {
        const p = getLocalPlayerPosition();
        if (p && (!automapCenterWx && !automapCenterWy)) {
          automapCenterWx = p.x;
          automapCenterWy = p.y;
        }
      }
      drawAutomapCanvas();
      startAutomapAnimation();
    }, 40);
  }
}

function toggleAutoSwitch() {
  autoDoorSwitch = !autoDoorSwitch;
  const btn = document.getElementById('btnAutoSwitch');
  if (btn) {
    btn.className = autoDoorSwitch ? 'map-mode-btn armed' : 'map-mode-btn';
    btn.innerText = `🔄 Auto-Door Switch: ${autoDoorSwitch ? 'ON' : 'OFF'}`;
  }
}

function enterInteriorFromWorld(locId) {
  if (locId) {
    selectedMapLocId = locId;
  }
  userManuallySelectedLocal = true;
  setMapMode('local');
  const wrap = document.getElementById('localMapWrap');
  if (wrap) wrap.scrollIntoView({behavior: 'smooth', block: 'center'});
}

function exitToWorldMap(locId) {
  const targetId = locId || selectedMapLocId;
  userManuallySelectedLocal = false;
  setMapMode('world');

  let targetLoc = null;
  if (targetId) {
    if (appData?.locations) targetLoc = appData.locations.find(l => l.id === targetId);
    if (!targetLoc && appData?.all_pois) targetLoc = appData.all_pois.find(p => p.id === targetId || `poi_${p.refr_fid}` === targetId);
    if (!targetLoc && appData?.floorplans && appData.floorplans[targetId]) {
      const fp = appData.floorplans[targetId];
      if (appData?.locations) targetLoc = appData.locations.find(l => l.name.toLowerCase() === fp.name.toLowerCase());
    }
  }

  if (targetLoc && targetLoc.coords) {
    centerOnCoords(targetLoc.coords.x, targetLoc.coords.y, 3.4);
    selectedMapLocId = targetLoc.id;
  } else {
    centerOnPlayer(3.2);
  }
}

async function requestLiveLocalMap() {
  try {
    const res = await fetch('/api/request_local_map', {method: 'POST'});
    const data = await res.json();
    if (data.ok) {
      setTimeout(fetchStatus, 350);
    }
  } catch (e) {}
}

let automapZoom = 0.22;
let automapCenterWx = 0, automapCenterWy = 0;
let automapTiles = new Map();
let automapInitialFitted = false;
let lastLiveAutomapCellId = null;
let isDraggingAutomap = false;
let automapDragStartX = 0, automapDragStartY = 0;
let automapPinchDist = 0;
let automapEventsInitialized = false;
let automapCrispMode = true;
let automapSelectedFloor = 'auto'; // 'auto', 'all', or integer floor index (-2, -1, 0, 1...)
let automapPlayerFloor = 0;

function setAutomapFloor(fl) {
  automapSelectedFloor = fl;
  updateFloorControlsUI();
  drawAutomapCanvas();
}

function stepAutomapFloor(delta) {
  const floors = getAvailableAutomapFloors();
  if (floors.length === 0) return;
  
  let current = (automapSelectedFloor === 'auto' || automapSelectedFloor === 'all') ? automapPlayerFloor : automapSelectedFloor;
  let idx = floors.indexOf(current);
  if (idx === -1) idx = 0;
  
  let nextIdx = idx + delta;
  if (nextIdx < 0) nextIdx = 0;
  if (nextIdx >= floors.length) nextIdx = floors.length - 1;
  
  setAutomapFloor(floors[nextIdx]);
}

function getAvailableAutomapFloors() {
  const set = new Set([0]);
  for (const t of automapTiles.values()) {
    set.add((typeof t.floor === 'number') ? t.floor : 0);
  }
  return Array.from(set).sort((a, b) => b - a); // Highest floor first
}

function updateFloorControlsUI() {
  const badge = document.getElementById('automapFloorBadge');
  const btnAuto = document.getElementById('btnFloorAuto');
  const btnAll = document.getElementById('btnFloorAll');
  if (btnAuto) {
    btnAuto.style.background = (automapSelectedFloor === 'auto') ? 'rgba(34,255,85,0.3)' : 'rgba(20,5,5,0.6)';
    btnAuto.style.color = (automapSelectedFloor === 'auto') ? '#ffffff' : '#88d89e';
  }
  if (btnAll) {
    btnAll.style.background = (automapSelectedFloor === 'all') ? 'rgba(255,184,43,0.3)' : 'rgba(20,5,5,0.6)';
    btnAll.style.color = (automapSelectedFloor === 'all') ? '#ffb82b' : '#88d89e';
  }
  if (badge) {
    if (automapSelectedFloor === 'all') {
      badge.innerText = '👁️ ALLA';
      badge.style.color = '#ffb82b';
      badge.style.borderColor = '#ffb82b';
    } else if (automapSelectedFloor === 'auto') {
      badge.innerText = `● AUTO (${automapPlayerFloor})`;
      badge.style.color = '#22ff55';
      badge.style.borderColor = '#22ff55';
    } else {
      badge.innerText = `🛗 PLAN ${automapSelectedFloor}`;
      badge.style.color = '#00ffff';
      badge.style.borderColor = '#00ffff';
    }
  }
}

function toggleAutomapCrispMode() {
  automapCrispMode = !automapCrispMode;
  const btn = document.getElementById('automapCrispBtn');
  if (btn) btn.innerText = automapCrispMode ? '🔍 Skarp CRT: PÅ' : '💧 Mjuk bild: PÅ';
  drawAutomapCanvas();
}

function initAutomapEvents() {
  if (automapEventsInitialized) return;
  const canvas = document.getElementById('localAutomapCanvas');
  if (!canvas) return;
  automapEventsInitialized = true;

  canvas.addEventListener('mousedown', e => {
    isDraggingAutomap = true;
    automapDragStartX = e.clientX;
    automapDragStartY = e.clientY;
    canvas.style.cursor = 'grabbing';
  });

  window.addEventListener('mousemove', e => {
    if (!isDraggingAutomap) return;
    const dx = e.clientX - automapDragStartX;
    const dy = e.clientY - automapDragStartY;
    automapDragStartX = e.clientX;
    automapDragStartY = e.clientY;

    automapCenterWx -= dx / automapZoom;
    automapCenterWy += dy / automapZoom;
    drawAutomapCanvas();
  });

  window.addEventListener('mouseup', () => {
    if (isDraggingAutomap) {
      isDraggingAutomap = false;
      const c = document.getElementById('localAutomapCanvas');
      if (c) c.style.cursor = 'grab';
    }
  });

  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    if (e.ctrlKey) {
      if (e.deltaY < 0) {
        stepAutomapFloor(1); // Ctrl + Scroll Up -> Floor Up
      } else if (e.deltaY > 0) {
        stepAutomapFloor(-1); // Ctrl + Scroll Down -> Floor Down
      }
      return;
    }
    const rect = canvas.getBoundingClientRect();
    const mouseSx = e.clientX - rect.left;
    const mouseSy = e.clientY - rect.top;

    const cursorWx = automapCenterWx + (mouseSx - canvas.width / 2) / automapZoom;
    const cursorWy = automapCenterWy - (mouseSy - canvas.height / 2) / automapZoom;

    const factor = e.deltaY < 0 ? 1.25 : 0.8;
    automapZoom = Math.max(0.01, Math.min(25.0, automapZoom * factor));

    automapCenterWx = cursorWx - (mouseSx - canvas.width / 2) / automapZoom;
    automapCenterWy = cursorWy + (mouseSy - canvas.height / 2) / automapZoom;
    drawAutomapCanvas();
  }, { passive: false });

  canvas.addEventListener('touchstart', e => {
    if (e.touches.length === 1) {
      isDraggingAutomap = true;
      automapDragStartX = e.touches[0].clientX;
      automapDragStartY = e.touches[0].clientY;
    } else if (e.touches.length === 2) {
      isDraggingAutomap = false;
      const dx = e.touches[0].clientX - e.touches[1].clientX;
      const dy = e.touches[0].clientY - e.touches[1].clientY;
      automapPinchDist = Math.hypot(dx, dy);
    }
  }, { passive: true });

  canvas.addEventListener('touchmove', e => {
    if (e.touches.length === 1 && isDraggingAutomap) {
      e.preventDefault();
      const dx = e.touches[0].clientX - automapDragStartX;
      const dy = e.touches[0].clientY - automapDragStartY;
      automapDragStartX = e.touches[0].clientX;
      automapDragStartY = e.touches[0].clientY;

      automapCenterWx -= dx / automapZoom;
      automapCenterWy += dy / automapZoom;
      drawAutomapCanvas();
    } else if (e.touches.length === 2) {
      e.preventDefault();
      const dx = e.touches[0].clientX - e.touches[1].clientX;
      const dy = e.touches[0].clientY - e.touches[1].clientY;
      const newDist = Math.hypot(dx, dy);
      if (automapPinchDist > 5) {
        const factor = newDist / automapPinchDist;
        automapZoom = Math.max(0.01, Math.min(25.0, automapZoom * factor));
        drawAutomapCanvas();
      }
      automapPinchDist = newDist;
    }
  }, { passive: false });

  canvas.addEventListener('touchend', () => {
    isDraggingAutomap = false;
    automapPinchDist = 0;
  });

  window.addEventListener('resize', () => {
    drawAutomapCanvas();
  });
}

function zoomAutomap(factor) {
  automapZoom = Math.max(0.01, Math.min(25.0, automapZoom * factor));
  drawAutomapCanvas();
}

let viewedAutomapCellId = 'auto';

function getLocalPlayerPosition() {
  const currentCell = (viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_id || 'Commonwealth');

  // If viewing an interior dungeon/facility
  if (currentCell !== 'Commonwealth') {
    // 1. Live companion protocol stream (HIGHEST PRIORITY - Real-time moving coordinates & heading!)
    const compMarker = appData?.companion?.player_marker;
    if (compMarker && (compMarker.cell_id === currentCell || !compMarker.cell_id)) {
      return {
        x: compMarker.x,
        y: compMarker.y,
        z: compMarker.z || 0,
        floor: (typeof compMarker.floor === 'number') ? compMarker.floor : 0,
        heading: typeof compMarker.heading === 'number' ? compMarker.heading : 0,
        source: 'live_stream',
        cell_id: currentCell
      };
    }
    // 2. Save file interior coords (Fallback if companion not connected)
    if (appData?.interior_coords && (appData.interior_coords.cell_id === currentCell || !appData.interior_coords.cell_id)) {
      return {
        x: appData.interior_coords.x,
        y: appData.interior_coords.y,
        z: appData.interior_coords.z || 0,
        floor: 0,
        heading: 0,
        source: 'save_interior',
        cell_id: currentCell
      };
    }
    // If browsing an archived dungeon where player is not currently present, center of latest tile
    if (automapTiles.size > 0) {
      const tilesArr = Array.from(automapTiles.values());
      const latestTile = tilesArr[tilesArr.length - 1];
      if (latestTile && latestTile.nw && latestTile.ne && latestTile.sw) {
        return {
          x: (latestTile.nw.x + latestTile.ne.x) / 2,
          y: (latestTile.nw.y + latestTile.sw.y) / 2,
          heading: 0,
          source: 'tile_center',
          cell_id: currentCell
        };
      }
    }
    return null;
  }

  // Otherwise viewing Commonwealth exterior
  const compMarker = appData?.companion?.player_marker;
  if (compMarker && (compMarker.is_exterior || compMarker.cell_id === 'Commonwealth')) {
    return {
      x: compMarker.x,
      y: compMarker.y,
      heading: typeof compMarker.heading === 'number' ? compMarker.heading : 0,
      source: 'live_stream',
      cell_id: 'Commonwealth'
    };
  }

  if (appData?.player_coords && typeof appData.player_coords.x === 'number') {
    return {
      x: appData.player_coords.x,
      y: appData.player_coords.y,
      heading: 0,
      source: 'player_coords',
      cell_id: 'Commonwealth'
    };
  }

  return null;
}

function computeTileBounds(nw, ne, sw) {
  if (!nw || !ne || !sw) return null;
  const c4_x = sw.x + (ne.x - nw.x);
  const c4_y = sw.y + (ne.y - nw.y);
  const min_x = Math.min(nw.x, ne.x, sw.x, c4_x);
  const max_x = Math.max(nw.x, ne.x, sw.x, c4_x);
  const min_y = Math.min(nw.y, ne.y, sw.y, c4_y);
  const max_y = Math.max(nw.y, ne.y, sw.y, c4_y);
  return {
    min_x,
    max_x,
    min_y,
    max_y,
    span_x: max_x - min_x,
    span_y: max_y - min_y
  };
}

function centerAutomapOnPlayer() {
  const p = getLocalPlayerPosition();
  if (p) {
    automapCenterWx = p.x;
    automapCenterWy = p.y;
    drawAutomapCanvas();
  } else {
    fitAllAutomapTiles();
  }
}

let automapAnimTimer = null;
function startAutomapAnimation() {
  if (automapAnimTimer) return;
  automapAnimTimer = setInterval(() => {
    if (currentMapMode === 'local') {
      drawAutomapCanvas();
    } else {
      clearInterval(automapAnimTimer);
      automapAnimTimer = null;
    }
  }, 120);
}

function fitAllAutomapTiles() {
  const canvas = document.getElementById('localAutomapCanvas');
  if (!canvas || automapTiles.size === 0) return;

  const rect = canvas.getBoundingClientRect();
  if (rect.width < 10 || rect.height < 10) {
    // Canvas is hidden or not laid out yet (e.g. world map mode). Defer fitting!
    return;
  }

  let minX = Infinity, maxX = -Infinity;
  let minY = Infinity, maxY = -Infinity;

  for (const t of automapTiles.values()) {
    if (t.min_x < minX) minX = t.min_x;
    if (t.max_x > maxX) maxX = t.max_x;
    if (t.min_y < minY) minY = t.min_y;
    if (t.max_y > maxY) maxY = t.max_y;
  }

  if (minX === Infinity) return;

  automapCenterWx = (minX + maxX) / 2;
  automapCenterWy = (minY + maxY) / 2;

  const spanX = maxX - minX;
  const spanY = maxY - minY;
  const W = rect.width;
  const H = rect.height;

  const fitZoomX = (W * 0.88) / Math.max(100, spanX);
  const fitZoomY = (H * 0.88) / Math.max(100, spanY);
  automapZoom = Math.max(0.02, Math.min(1.2, Math.min(fitZoomX, fitZoomY)));

  automapInitialFitted = true;
  drawAutomapCanvas();
}

async function clearAutomapTiles() {
  const cellName = (viewedAutomapCellId && viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_name || 'aktuell zon');
  const ok = confirm(`⚠️ VARNING: Detta raderar ALLA sparade kartsektioner permanent från hårddisken för '${cellName}'.\n\nÄr du helt säker på att du vill nollställa kartan för denna zon?`);
  if (!ok) return;
  await fetch('/api/local_map/clear', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({cell_id: viewedAutomapCellId !== 'auto' ? viewedAutomapCellId : ''})
  });
  automapTiles.clear();
  automapInitialFitted = false;
  drawAutomapCanvas();
  const tc = document.getElementById('automapTileCount');
  if (tc) tc.innerText = '0';
  const as = document.getElementById('automapAreaSpan');
  if (as) as.innerText = 'Zon-kartor rensade. Väntar på ny data...';
}

async function consolidateCurrentAutomapCell() {
  const cellId = (viewedAutomapCellId && viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_id || 'Commonwealth');
  const cellName = (viewedAutomapCellId && viewedAutomapCellId !== 'auto') ? viewedAutomapCellId : (appData?.companion?.active_cell_name || 'aktuell zon');
  const as = document.getElementById('automapAreaSpan');
  if (as) as.innerHTML = '<span style="color:#ffcc00;">⏳ Konsoliderar och slår ihop sektioner till 1 master-fil...</span>';
  try {
    const res = await fetch('/api/local_map/consolidate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cell_id: cellId})
    });
    const d = await res.json();
    if (d && d.ok) {
      if (d.already_consolidated) {
        alert(`Zonen '${cellName}' är redan konsoliderad till 1 master-fil.`);
      } else {
        alert(`✨ Konsolidering klar!\n\n${d.processed_tiles} kartsektioner slogs ihop till en enda master-karta (composite.png, ${d.composite_size_kb} KB).\n${d.deleted_files} lösa .png-filer städades bort från hårddisken!`);
      }
      await switchAutomapFacility(cellId);
    } else {
      alert("Kunde inte konsolidera: " + (d?.reason || "Okänt fel"));
    }
  } catch (e) {
    alert("Nätverksfel vid konsolidering: " + e);
  }
}

async function switchAutomapFacility(cellId) {
  if (!cellId) return;
  viewedAutomapCellId = cellId;
  automapTiles.clear();
  automapInitialFitted = false;

  const targetCell = (cellId === 'auto') ? (appData?.companion?.active_cell_id || 'Commonwealth') : cellId;

  try {
    const res = await fetch('/api/local_map/tiles/' + encodeURIComponent(targetCell));
    const data = await res.json();
    if (data && data.tiles) {
      for (const m of data.tiles) {
        const img = new Image();
        img.onload = () => {
          if (currentMapMode === 'local' && (viewedAutomapCellId === cellId || (cellId === 'auto' && viewedAutomapCellId === 'auto'))) {
            drawAutomapCanvas();
          }
          if (!automapInitialFitted && automapTiles.size > 0) {
            fitAllAutomapTiles();
          }
        };
        img.src = '/api/local_map/tile/' + encodeURIComponent(targetCell) + '/' + m.id;
        const b = (m.nw && m.ne && m.sw) ? computeTileBounds(m.nw, m.ne, m.sw) : null;
        automapTiles.set(m.id, { ...m, ...(b || {}), img });
      }
    }
  } catch (e) {}

  drawAutomapCanvas();
  setTimeout(fitAllAutomapTiles, 150);
}

function exportAutomapComposite() {
  if (automapTiles.size === 0) {
    alert('No automap tiles collected yet to export!');
    return;
  }

  let minX = Infinity, maxX = -Infinity;
  let minY = Infinity, maxY = -Infinity;

  for (const t of automapTiles.values()) {
    if (t.min_x < minX) minX = t.min_x;
    if (t.max_x > maxX) maxX = t.max_x;
    if (t.min_y < minY) minY = t.min_y;
    if (t.max_y > maxY) maxY = t.max_y;
  }

  const spanX = maxX - minX;
  const spanY = maxY - minY;

  let exportScale = 0.5;
  if (spanX * exportScale > 4096 || spanY * exportScale > 4096) {
    exportScale = 4096 / Math.max(spanX, spanY);
  }

  const outW = Math.max(300, Math.floor(spanX * exportScale));
  const outH = Math.max(300, Math.floor(spanY * exportScale));

  const offCanvas = document.createElement('canvas');
  offCanvas.width = outW;
  offCanvas.height = outH;
  const offCtx = offCanvas.getContext('2d');

  offCtx.fillStyle = '#020904';
  offCtx.fillRect(0, 0, outW, outH);

  for (const t of automapTiles.values()) {
    if (t.img && t.img.complete && t.img.naturalWidth > 0) {
      if (t.nw && t.ne && t.sw) {
        const nw_ox = (t.nw.x - minX) * exportScale;
        const nw_oy = (maxY - t.nw.y) * exportScale;
        const u_x = (t.ne.x - t.nw.x) * exportScale;
        const u_y = -(t.ne.y - t.nw.y) * exportScale;
        const v_x = (t.sw.x - t.nw.x) * exportScale;
        const v_y = -(t.sw.y - t.nw.y) * exportScale;
        offCtx.save();
        offCtx.translate(nw_ox, nw_oy);
        offCtx.transform(
          u_x / t.width,
          u_y / t.width,
          v_x / t.height,
          v_y / t.height,
          0,
          0
        );
        offCtx.drawImage(t.img, 0, 0);
        offCtx.restore();
      } else {
        const tsx = (t.min_x - minX) * exportScale;
        const tsy = (maxY - t.max_y) * exportScale;
        const tsw = t.span_x * exportScale;
        const tsh = t.span_y * exportScale;
        offCtx.drawImage(t.img, tsx, tsy, tsw, tsh);
      }
    }
  }

  const link = document.createElement('a');
  link.download = `Fallout4_Stitched_Map_${Date.now()}.png`;
  link.href = offCanvas.toDataURL('image/png');
  link.click();
}

function toggleAutomapFullscreen() {
  const wrap = document.getElementById('localAutomapCanvasWrap');
  if (!wrap) return;
  if (!document.fullscreenElement) {
    wrap.requestFullscreen().catch(() => {});
  } else {
    document.exitFullscreen().catch(() => {});
  }
}

function drawAutomapCanvas() {
  const canvas = document.getElementById('localAutomapCanvas');
  if (!canvas) return;
  initAutomapEvents();

  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const targetW = Math.max(10, Math.floor(rect.width * dpr));
  const targetH = Math.max(10, Math.floor(rect.height * dpr));
  if (canvas.width !== targetW || canvas.height !== targetH) {
    canvas.width = targetW;
    canvas.height = targetH;
  }

  const ctx = canvas.getContext('2d');
  ctx.save();
  ctx.scale(dpr, dpr);
  ctx.imageSmoothingEnabled = !automapCrispMode;

  const W = rect.width, H = rect.height;

  // Background
  ctx.fillStyle = '#020904';
  ctx.fillRect(0, 0, W, H);

  // Auto-fit if coordinates are uninitialized
  if (automapTiles.size > 0 && automapCenterWx === 0 && automapCenterWy === 0) {
    fitAllAutomapTiles();
  }

  // 1. Subtle architectural grid lines (every 500 game units = ~7.1 meters)
  const gridSize = 500 * automapZoom;
  if (gridSize > 12) {
    ctx.strokeStyle = 'rgba(34, 255, 85, 0.07)';
    ctx.lineWidth = 1;
    const startX = ((W / 2 - automapCenterWx * automapZoom) % gridSize + gridSize) % gridSize;
    const startY = ((H / 2 + automapCenterWy * automapZoom) % gridSize + gridSize) % gridSize;

    ctx.beginPath();
    for (let x = startX; x < W; x += gridSize) {
      ctx.moveTo(x, 0); ctx.lineTo(x, H);
    }
    for (let y = startY; y < H; y += gridSize) {
      ctx.moveTo(0, y); ctx.lineTo(W, y);
    }
    ctx.stroke();
  }

  // 2. Draw all stitched tiles (Two-pass Z-Floor rendering: Pass 1 ghost blueprints, Pass 2 active floor)
  let loadedCount = 0;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  const effectiveFloor = (automapSelectedFloor === 'auto') ? automapPlayerFloor : automapSelectedFloor;

  for (let pass = 1; pass <= 2; pass++) {
    for (const tile of automapTiles.values()) {
      if (pass === 1) {
        if (tile.min_x < minX) minX = tile.min_x;
        if (tile.max_x > maxX) maxX = tile.max_x;
        if (tile.min_y < minY) minY = tile.min_y;
        if (tile.max_y > maxY) maxY = tile.max_y;
      }

      if (tile.img && tile.img.complete && tile.img.naturalWidth > 0) {
        if (pass === 1) loadedCount++;

        let nw_sx, nw_sy, u_sx, u_sy, v_sx, v_sy;
        if (tile.nw && tile.ne && tile.sw) {
          nw_sx = W / 2 + (tile.nw.x - automapCenterWx) * automapZoom;
          nw_sy = H / 2 - (tile.nw.y - automapCenterWy) * automapZoom;
          u_sx = (tile.ne.x - tile.nw.x) * automapZoom;
          u_sy = -(tile.ne.y - tile.nw.y) * automapZoom;
          v_sx = (tile.sw.x - tile.nw.x) * automapZoom;
          v_sy = -(tile.sw.y - tile.nw.y) * automapZoom;
        } else {
          nw_sx = W / 2 + (tile.min_x - automapCenterWx) * automapZoom;
          nw_sy = H / 2 - (tile.max_y - automapCenterWy) * automapZoom;
          u_sx = tile.span_x * automapZoom;
          u_sy = 0;
          v_sx = 0;
          v_sy = tile.span_y * automapZoom;
        }

        const min_sx = Math.min(nw_sx, nw_sx + u_sx, nw_sx + v_sx, nw_sx + u_sx + v_sx);
        const max_sx = Math.max(nw_sx, nw_sx + u_sx, nw_sx + v_sx, nw_sx + u_sx + v_sx);
        const min_sy = Math.min(nw_sy, nw_sy + u_sy, nw_sy + v_sy, nw_sy + u_sy + v_sy);
        const max_sy = Math.max(nw_sy, nw_sy + u_sy, nw_sy + v_sy, nw_sy + u_sy + v_sy);

        if (max_sx < -50 || min_sx > W + 50 || max_sy < -50 || min_sy > H + 50) continue;

        const tileFloor = (typeof tile.floor === 'number') ? tile.floor : 0;
        const isFloorActive = (automapSelectedFloor === 'all') || (tileFloor === effectiveFloor);

        // Pass 1 draws inactive floors (or everything if 'all'); Pass 2 draws active floor on top
        if (pass === 1 && isFloorActive && automapSelectedFloor !== 'all') continue;
        if (pass === 2 && !isFloorActive) continue;

        ctx.save();
        if (isFloorActive) {
          ctx.globalAlpha = 1.0;
        } else {
          // Super diffuse, transparent ghost blueprint (14% opacity)
          ctx.globalAlpha = 0.14;
        }

        ctx.save();
        ctx.translate(nw_sx, nw_sy);
        ctx.transform(
          u_sx / tile.width,
          u_sy / tile.width,
          v_sx / tile.height,
          v_sy / tile.height,
          0,
          0
        );
        ctx.drawImage(tile.img, 0, 0);
        ctx.restore();

        // Section boundary dashed frame in screen space
        if (isFloorActive) {
          ctx.strokeStyle = 'rgba(34, 255, 85, 0.25)';
          ctx.setLineDash([4, 6]);
        } else {
          ctx.strokeStyle = 'rgba(34, 255, 85, 0.05)';
          ctx.setLineDash([2, 8]);
        }
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(nw_sx, nw_sy);
        ctx.lineTo(nw_sx + u_sx, nw_sy + u_sy);
        ctx.lineTo(nw_sx + u_sx + v_sx, nw_sy + u_sy + v_sy);
        ctx.lineTo(nw_sx + v_sx, nw_sy + v_sy);
        ctx.closePath();
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.restore();
      }
    }
  }

  // 3. If no tiles loaded yet, show waiting banner
  if (loadedCount === 0) {
    ctx.fillStyle = '#22ff55';
    ctx.font = '14px Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.fillText('📡 AWAITING LOCAL MAP SNAPSHOT FROM FALLOUT 4...', W / 2, H / 2 - 10);
    ctx.fillStyle = '#88d89e';
    ctx.font = '12px Consolas, monospace';
    ctx.fillText('Connected over TCP Port 27000. Snapshots will stitch automatically as you explore!', W / 2, H / 2 + 15);
    ctx.textAlign = 'left';
  }

  // 3b. Draw Pip-Boy Local Map Player Arrow / Chevron Cursor
  const pPos = getLocalPlayerPosition();
  if (pPos) {
    const psx = W / 2 + (pPos.x - automapCenterWx) * automapZoom;
    const psy = H / 2 - (pPos.y - automapCenterWy) * automapZoom;

    // Draw pulsating sonar wave rings centered on player
    const nowTime = Date.now();
    const pulse1 = (nowTime % 1800) / 1800;
    const pulse2 = ((nowTime + 900) % 1800) / 1800;

    ctx.save();

    // Pulse rings
    ctx.strokeStyle = `rgba(34, 255, 85, ${0.70 * (1 - pulse1)})`;
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(psx, psy, 12 + pulse1 * 30, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = `rgba(34, 255, 85, ${0.45 * (1 - pulse2)})`;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(psx, psy, 12 + pulse2 * 30, 0, Math.PI * 2);
    ctx.stroke();

    // Subtle distance ring (10 meters = ~700 units)
    const r10m = 700 * automapZoom;
    if (r10m > 20 && r10m < Math.max(W, H)) {
      ctx.strokeStyle = 'rgba(34, 255, 85, 0.22)';
      ctx.lineWidth = 1;
      ctx.setLineDash([3, 5]);
      ctx.beginPath();
      ctx.arc(psx, psy, r10m, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.font = '9px Consolas, monospace';
      ctx.fillStyle = 'rgba(34, 255, 85, 0.55)';
      ctx.fillText('10m', psx + 4, psy - r10m + 10);
    }

    // Directional chevron orientation
    ctx.translate(psx, psy);
    const rotRad = ((pPos.heading || 0) * Math.PI) / 180;
    ctx.rotate(rotRad);

    // Forward vision cone / flashlight glow
    const coneGrad = ctx.createRadialGradient(0, 0, 4, 0, -45, 65);
    coneGrad.addColorStop(0, 'rgba(34, 255, 85, 0.45)');
    coneGrad.addColorStop(0.5, 'rgba(34, 255, 85, 0.12)');
    coneGrad.addColorStop(1, 'rgba(34, 255, 85, 0)');
    ctx.fillStyle = coneGrad;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, 65, -Math.PI / 2 - 0.45, -Math.PI / 2 + 0.45);
    ctx.closePath();
    ctx.fill();

    // Authentic Pip-Boy Arrow / Chevron shape
    ctx.beginPath();
    ctx.moveTo(0, -18);      // Forward tip
    ctx.lineTo(12, 12);      // Right fin
    ctx.lineTo(0, 4);        // Inverted rear notch
    ctx.lineTo(-12, 12);     // Left fin
    ctx.closePath();

    ctx.fillStyle = '#22ff55';
    ctx.shadowColor = '#22ff55';
    ctx.shadowBlur = 14;
    ctx.fill();

    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Center core dot
    ctx.beginPath();
    ctx.arc(0, 0, 3, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    ctx.restore();

    // Player Name HUD Badge
    const pName = appData?.latest_save?.player_name || 'Daisy';
    ctx.font = 'bold 11px Consolas, monospace';
    const tagText = `🎯 ${pName} (You)`;
    const tw = ctx.measureText(tagText).width;
    const badgeW = tw + 18;
    const badgeH = 20;
    const badgeX = psx - badgeW / 2;
    const badgeY = psy - 32;

    ctx.fillStyle = 'rgba(2, 14, 6, 0.90)';
    ctx.fillRect(badgeX, badgeY, badgeW, badgeH);
    ctx.strokeStyle = '#22ff55';
    ctx.lineWidth = 1;
    ctx.strokeRect(badgeX, badgeY, badgeW, badgeH);

    ctx.fillStyle = '#ffffff';
    ctx.textAlign = 'center';
    ctx.fillText(tagText, psx, badgeY + 14);
    ctx.textAlign = 'left';
  }

  // 4. Update HUD pill & Scale bar
  const tc = document.getElementById('automapTileCount');
  const isConsolidated = automapTiles.has('composite');
  if (tc) {
    if (isConsolidated) {
      const orig = automapTiles.get('composite')?.original_sections;
      tc.innerText = orig ? `1 master-karta (${orig} sektioner)` : '1 sammanslagen master-karta';
    } else {
      tc.innerText = `${loadedCount} ${loadedCount === 1 ? 'sektion' : 'sektioner'}`;
    }
  }

  const as = document.getElementById('automapAreaSpan');
  if (as && minX !== Infinity) {
    const wm = Math.round((maxX - minX) / 70.0);
    const hm = Math.round((maxY - minY) / 70.0);
    as.innerText = `Area: ${wm}m × ${hm}m • ${isConsolidated ? 'Konsoliderad till 1 fil' : 'Live Stream ACTIVE'}`;
  }

  const sb = document.getElementById('automapScaleText');
  if (sb) {
    const px10m = Math.round(700 * automapZoom);
    sb.innerText = `Scale: [ ${px10m} px = 10 meters ]`;
  }
  ctx.restore();
}

function setFloorLevel(idx) {
  activeFloorplanLevel = idx;
  renderLocalInteriorMap();
}

function renderLocalInteriorMap() {
  const container = document.getElementById('localInteriorContent');
  if (!container) return;

  let loc = null;
  if (selectedMapLocId) {
    if (appData?.locations) loc = appData.locations.find(l => l.id === selectedMapLocId);
    if (!loc && appData?.all_pois) loc = appData.all_pois.find(p => p.id === selectedMapLocId || `poi_${p.refr_fid}` === selectedMapLocId);
    if (!loc && appData?.floorplans && appData.floorplans[selectedMapLocId]) {
      const fp = appData.floorplans[selectedMapLocId];
      loc = { id: selectedMapLocId, name: fp.name, cell_id: fp.cell_id, lore: fp.summary, threat: 'High', enemies: 'Hostiles present', items: [] };
    }
  }
  if (!loc) {
    loc = appData?.active_location;
  }

  const comp = appData?.companion || { connected: false, has_local_map: false };
  const hasLiveMap = comp.connected && comp.has_local_map && comp.local_map;

  let fp = null;
  if (loc) {
    if (appData?.floorplans) {
      fp = appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || (loc.cell_id && f.cell_id === loc.cell_id) || f.name.toLowerCase() === (loc.name || '').toLowerCase());
    }
  }

  if (!loc && !fp && !hasLiveMap) {
    container.innerHTML = `
      <div style="text-align:center; padding:50px 20px; color:#9effb5;">
        <div style="font-size:2rem; margin-bottom:12px;">🏢</div>
        <div style="font-size:1.1rem; font-weight:bold; margin-bottom:8px;">NO INTERIOR SELECTED</div>
        <div style="font-size:0.86rem; color:#88d89e; max-width:540px; margin:0 auto 16px auto; line-height:1.5;">
          Step through any dungeon door in-game (Auto-Door Switch is ON) or tap any building marker on the Commonwealth Map to enter its interior floorplan and local map!
        </div>
        <button class="map-mode-btn armed" onclick="setMapMode('world')">🗺️ Return to Commonwealth Map</button>
      </div>
    `;
    return;
  }

  const facilityName = fp?.name || loc?.name || (hasLiveMap ? 'INTERIOR CELL' : 'UNKNOWN FACILITY');
  const cellId = fp?.cell_id || loc?.cell_id || loc?.id || 'Interior';

  let liveMapHtml = '';
  if (!hasLiveMap) {
    liveMapHtml = `
      <div style="margin-bottom:14px; padding:9px 12px; background:rgba(255,184,43,0.08); border:1px solid rgba(255,184,43,0.35); border-radius:5px; font-size:0.8rem; color:#ffb82b; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
        <span>📡 <b>Pip-Boy Protocol Stream:</b> Set <i>Gameplay &gt; Pip-Boy App Enabled: ON</i> in Fallout 4 settings to enable real-time engine local map streaming!</span>
        <button style="padding:3px 9px; font-size:0.74rem; cursor:pointer;" onclick="requestLiveLocalMap()">Probe Connection</button>
      </div>
    `;
  }

  let blueprintHtml = '';
  if (fp) {
    let levelBtns = '';
    if (fp.levels && fp.levels.length > 1) {
      levelBtns = `
        <div style="display:flex; gap:6px; margin-bottom:10px; flex-wrap:wrap;">
          <span style="font-size:0.82rem; color:#9effb5; align-self:center; margin-right:4px;">Floor Levels:</span>
          ${fp.levels.map((lvl, idx) => `
            <button style="padding:4px 10px; font-size:0.78rem; font-weight:bold; cursor:pointer; border:1.5px solid ${idx === activeFloorplanLevel ? '#22ff55' : 'var(--pip-green-dim)'}; background:${idx === activeFloorplanLevel ? 'var(--pip-green)' : 'rgba(0,0,0,0.4)'}; color:${idx === activeFloorplanLevel ? '#031005' : 'var(--pip-green)'};" onclick="setFloorLevel(${idx})">
              ${lvl.level_name}
            </button>
          `).join('')}
        </div>
      `;
    }

    const curLevel = fp.levels[activeFloorplanLevel] || fp.levels[0];
    const levelSvg = curLevel ? `
      <div class="floorplan-svg-wrap">
        <svg viewBox="${curLevel.svg_viewbox}" xmlns="http://www.w3.org/2000/svg">
          ${curLevel.svg_content}
        </svg>
      </div>
    ` : '';

    let stepsHtml = '';
    if (fp.walkthrough_steps && fp.walkthrough_steps.length > 0) {
      stepsHtml = `
        <div style="margin-top:14px;">
          <div style="font-weight:bold; color:var(--pip-amber); font-size:0.92rem; margin-bottom:10px; display:flex; align-items:center; gap:6px;">
            <span>🚶 STEP-BY-STEP CLEARANCE WALKTHROUGH</span>
          </div>
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:10px;">
            ${fp.walkthrough_steps.map(s => `
              <div style="background:rgba(6,24,12,0.85); border:1px solid var(--pip-green-dim); border-left:3.5px solid #22ff55; border-radius:5px; padding:10px 12px;">
                <div style="font-weight:bold; color:#22ff55; font-size:0.86rem; margin-bottom:4px;">
                  ${s.step}. ${s.title}
                </div>
                <div style="color:#d8ffd9; font-size:0.82rem; line-height:1.45;">
                  ${s.desc}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }

    blueprintHtml = `
      <div style="margin-top:10px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <div style="font-weight:bold; color:#22ff55; font-size:0.92rem;">📐 ARCHITECTURAL BLUEPRINT &amp; ROOM SCHEMATICS</div>
        </div>
        ${levelBtns}
        ${levelSvg}
        ${stepsHtml}
      </div>
    `;
  } else {
    let itemsHtml = '';
    if (loc?.items && loc.items.length > 0) {
      itemsHtml = loc.items.map(renderItemCard).join('');
    } else {
      itemsHtml = `<div style="padding:10px; color:#8cd89e; font-size:0.84rem;">ℹ️ Scavenge this interior cell for ammunition, crafting components, and safe pre-war loot!</div>`;
    }
    const locksHtml = renderLocksBar(loc?.locks);

    blueprintHtml = `
      <div style="margin-top:10px;">
        <div style="margin-bottom:10px; padding:10px 12px; background:rgba(34,255,85,0.06); border-left:3px solid var(--pip-green); font-size:0.86rem; color:#d8ffd9;">
          📜 <b>Interior Field Notes:</b> ${loc?.lore || 'Interior cell. Connects back to the Commonwealth surface.'}
        </div>
        ${locksHtml}
        <div style="margin-top:10px;">
          <div style="font-weight:bold; color:var(--pip-amber); font-size:0.88rem; margin-bottom:6px;">🏆 Collectibles &amp; Valuables in this Interior:</div>
          ${itemsHtml}
        </div>
      </div>
    `;
  }

  container.innerHTML = `
    <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1.5px solid var(--pip-green); padding-bottom:8px; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
      <div>
        <div style="font-size:1.15rem; font-weight:bold; color:#ffffff; display:flex; align-items:center; gap:8px;">
          <span>📍 ${facilityName.toUpperCase()}</span>
          <span class="badge" style="background:rgba(34,255,85,0.18); border:1px solid #22ff55; color:#22ff55; font-size:0.75rem;">${cellId}</span>
        </div>
        <div style="font-size:0.8rem; color:#9effb5; margin-top:2px;">
          ${loc?.threat ? `⚠️ Threat: ${loc.threat} • ` : ''}${loc?.enemies ? `💀 Enemies: ${loc.enemies}` : ''}
        </div>
      </div>
      <button class="map-mode-btn" style="border-color:#ffb82b; color:#ffb82b;" onclick="exitToWorldMap('${loc?.id || ''}')">
        🚪 Walk Out Door to Commonwealth
      </button>
    </div>

    ${liveMapHtml}
    ${blueprintHtml}
  `;

  setTimeout(() => {
    drawAutomapCanvas();
    if (!automapInitialFitted && automapTiles.size > 0) {
      fitAllAutomapTiles();
    }
  }, 20);
}

function worldToUV(wx, wy) {
  return {
    u: (wx - WORLD_MIN_X) / WORLD_SPAN_X,
    v: (WORLD_MAX_Y - wy) / WORLD_SPAN_Y
  };
}

function centerOnPlayer(z) {
  if (z) mapZoom = z;
  let pWx = null, pWy = null;
  const compMarker = appData?.companion?.player_marker;
  if (compMarker && (compMarker.is_exterior || compMarker.cell_id === 'Commonwealth')) {
    pWx = compMarker.x;
    pWy = compMarker.y;
  } else if (appData?.player_coords && appData.player_coords.x !== null) {
    pWx = appData.player_coords.x;
    pWy = appData.player_coords.y;
  }
  if (pWx !== null && pWy !== null) {
    const uv = worldToUV(pWx, pWy);
    mapCenterU = uv.u;
    mapCenterV = uv.v;
  }
  drawPipboyMap();
}

function centerOnCoords(wx, wy, z) {
  if (z) mapZoom = z;
  const uv = worldToUV(wx, wy);
  mapCenterU = uv.u;
  mapCenterV = uv.v;
  drawPipboyMap();
  document.getElementById('pipboyMapCanvas').scrollIntoView({behavior: 'smooth', block: 'center'});
}

function zoomMap(factor) {
  mapZoom = Math.max(1.0, Math.min(45.0, mapZoom * factor));
  drawPipboyMap();
}

function resetMapView() {
  mapZoom = 1.05;
  mapCenterU = 0.5;
  mapCenterV = 0.5;
  drawPipboyMap();
}

function togglePAMapMarkers() {
  showPAMarkers = !showPAMarkers;
  const btn = document.getElementById('btnPAMarkers');
  btn.className = showPAMarkers ? 'armed' : '';
  btn.innerText = showPAMarkers ? '🛡️ Power Armors: ON' : '🛡️ Power Armors: OFF';
  drawPipboyMap();
}

function toggleAllMapMarkers() {
  showAll314Markers = !showAll314Markers;
  const btn = document.getElementById('btnAllMarkers');
  btn.className = showAll314Markers ? 'armed' : '';
  btn.innerText = showAll314Markers ? '⚪ All 314 Locations: ON' : '⚪ All 314 Locations: OFF';
  drawPipboyMap();
}

function toggleShowAllSettlements() {
  showAllSettlements = !showAllSettlements;
  const btn = document.getElementById('btnShowAllSettlements');
  btn.className = showAllSettlements ? 'armed' : '';
  btn.innerText = showAllSettlements ? 'Show all 28: ON' : 'Show all 28: OFF';
  renderSettlementsList();
    renderFactionGuide();
}

function drawPill(ctx, x, y, w, h, fill, stroke, strokeWidth) {
  const r = 4;
  ctx.save();
  ctx.beginPath();
  if (ctx.roundRect) {
    ctx.roundRect(x, y, w, h, r);
  } else {
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }
  if (fill) {
    ctx.fillStyle = fill;
    ctx.fill();
  }
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = strokeWidth || 1;
    ctx.stroke();
  }
  ctx.restore();
}

let mouseMapX = null;
let mouseMapY = null;
let hoveredSpiderItems = [];
let activeSpiderClusterKey = null;

function drawPipboyMap() {
  const canvas = document.getElementById('pipboyMapCanvas');
  if (!canvas) return;
  const rect = canvas.getBoundingClientRect();
  if (canvas.width !== Math.floor(rect.width) || canvas.height !== Math.floor(rect.height)) {
    canvas.width = Math.floor(rect.width);
    canvas.height = Math.floor(rect.height);
  }
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  ctx.fillStyle = '#030b04';
  ctx.fillRect(0, 0, W, H);

  const side = Math.min(W, H) * mapZoom;
  const originX = W / 2 - mapCenterU * side;
  const originY = H / 2 - mapCenterV * side;

  if (mapLoaded) {
    ctx.drawImage(mapImg, originX, originY, side, side);
  }

  // 0. Draw Stitched Commonwealth Local Map Overlays (Explored high-res phosphor engine chunks)
  if (showLocalMapOverlays && outdoorMapTiles.size > 0) {
    for (const tile of outdoorMapTiles.values()) {
      if (tile.img && tile.img.complete && tile.img.naturalWidth > 0) {
        const uv_tl = worldToUV(tile.min_x, tile.max_y);
        const uv_br = worldToUV(tile.max_x, tile.min_y);
        const tsx = originX + uv_tl.u * side;
        const tsy = originY + uv_tl.v * side;
        const tsw = (uv_br.u - uv_tl.u) * side;
        const tsh = (uv_br.v - uv_tl.v) * side;

        if (tsx + tsw < -50 || tsx > W + 50 || tsy + tsh < -50 || tsy > H + 50) continue;

        ctx.drawImage(tile.img, tsx, tsy, tsw, tsh);

        if (mapZoom >= 2.2) {
          ctx.strokeStyle = 'rgba(34, 255, 85, 0.4)';
          ctx.setLineDash([3, 4]);
          ctx.lineWidth = 1.0;
          ctx.strokeRect(tsx, tsy, tsw, tsh);
          ctx.setLineDash([]);
        }
      }
    }
  }

  const labelCandidates = [];
  hoveredSpiderItems = [];

  // 1. Draw all 314 vanilla map markers
  if (showAll314Markers && allMarkersData.length > 0) {
    for (const m of allMarkersData) {
      const uv = worldToUV(m.x, m.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -20 || sx > W + 20 || sy < -20 || sy > H + 20) continue;

      const isSelected = (selectedMapLocId === `poi_${m.refr_fid}` || selectedMapLocId === m.name);

      if (isSelected) {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.arc(sx, sy, 7.5, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = '#22ff55';
        ctx.beginPath();
        ctx.arc(sx, sy, 4.5, 0, Math.PI * 2);
        ctx.fill();

        labelCandidates.push({
          id: `poi_${m.refr_fid}`,
          name: m.name,
          displayTitle: m.name,
          sx: sx,
          sy: sy,
          color: '#ffffff',
          isSelected: true,
          priority: 90,
          kind: 'poi',
          raw: m
        });
      } else {
        ctx.fillStyle = 'rgba(34, 255, 85, 0.45)';
        ctx.beginPath();
        ctx.arc(sx, sy, 2.8, 0, Math.PI * 2);
        ctx.fill();

        if (mapZoom >= 2.8) {
          const isDupe = (appData?.settlements && appData.settlements.some(s => s.name.toLowerCase() === m.name.toLowerCase())) ||
                         (appData?.locations && appData.locations.some(l => l.name.toLowerCase() === m.name.toLowerCase()));
          if (!isDupe) {
            labelCandidates.push({
              id: `poi_${m.refr_fid}`,
              name: m.name,
              displayTitle: m.name,
              sx: sx,
              sy: sy,
              color: 'rgba(180, 255, 200, 0.85)',
              isSelected: false,
              priority: 30,
              kind: 'poi',
              raw: m
            });
          }
        }
      }
    }
  }

  // 2. Draw owned Settlements as distinct house squares
  if (appData && appData.settlements) {
    for (const st of appData.settlements) {
      if (!st.owned && !showAllSettlements) continue;
      const uv = worldToUV(st.x, st.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const hasWarn = st.warnings && st.warnings.length > 0;
      ctx.fillStyle = st.owned ? (hasWarn ? '#ff8833' : '#22ff55') : 'rgba(120, 180, 130, 0.35)';
      ctx.strokeStyle = '#021004';
      ctx.lineWidth = 1.5;
      ctx.fillRect(sx - 5, sy - 5, 10, 10);
      ctx.strokeRect(sx - 5, sy - 5, 10, 10);

      const isSel = (selectedMapLocId === (st.id || st.name));
      if (st.owned && (mapZoom >= 1.6 || hasWarn || isSel)) {
        labelCandidates.push({
          id: st.id || st.name,
          name: st.name,
          displayTitle: `🏠 ${st.name}${st.owned ? ` (${st.happiness}%)` : ''}`,
          sx: sx,
          sy: sy,
          color: hasWarn ? '#ffaa44' : '#a8ffbe',
          isSelected: isSel,
          priority: isSel ? 92 : 60,
          kind: 'settlement',
          raw: st
        });
      }
    }
  }

  // 3. Draw Power Armor spawns as purple diamonds
  if (showPAMarkers && appData && appData.power_armors) {
    for (const pa of appData.power_armors) {
      const uv = worldToUV(pa.x, pa.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -30 || sx > W + 30 || sy < -30 || sy > H + 30) continue;

      const r = pa.claimed ? 4.0 : 6.0;
      ctx.fillStyle = pa.claimed ? 'rgba(140, 90, 200, 0.38)' : '#c466ff';
      ctx.beginPath();
      ctx.moveTo(sx, sy - r);
      ctx.lineTo(sx + r, sy);
      ctx.lineTo(sx, sy + r);
      ctx.lineTo(sx - r, sy);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = '#05020a';
      ctx.lineWidth = 1.3;
      ctx.stroke();

      if (!pa.claimed && mapZoom >= 2.1) {
        labelCandidates.push({
          id: `pa_${pa.refr_hex}`,
          name: pa.name,
          displayTitle: `🛡️ PA (${pa.suit_label})`,
          sx: sx,
          sy: sy,
          color: '#e0b3ff',
          isSelected: false,
          priority: 50,
          kind: 'pa',
          raw: pa
        });
      }
    }
  }

  // 4. Draw Unmarked Secrets as bright cyan circles with eye glyphs
  if (showUnmarkedSecrets && appData && appData.unmarked_secrets) {
    for (const sec of appData.unmarked_secrets) {
      const uv = worldToUV(sec.x, sec.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const isSelected = (selectedMapLocId === sec.id);
      const r = isSelected ? 8.0 : 5.8;

      ctx.fillStyle = isSelected ? '#ffffff' : '#00e5ff';
      ctx.strokeStyle = '#021820';
      ctx.lineWidth = isSelected ? 2.5 : 1.8;

      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      if (isSelected || mapZoom >= 1.6) {
        labelCandidates.push({
          id: sec.id,
          name: sec.name,
          displayTitle: `👁️ ${sec.name}`,
          sx: sx,
          sy: sy,
          color: isSelected ? '#ffffff' : '#80f0ff',
          isSelected: isSelected,
          priority: isSelected ? 96 : 80,
          kind: 'secret',
          raw: sec
        });
      }
    }
  }

  // 5. Draw collectible & lock locations
  if (appData && appData.locations) {
    for (const loc of appData.locations) {
      if (!loc.coords) continue;
      const uv = worldToUV(loc.coords.x, loc.coords.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const hasUncolBobble = loc.items.some(i => i.type === 'bobblehead' && !i.collected);
      const hasUncolOther = loc.remaining_count > 0;
      const hasLocked = loc.locked_count > 0;
      const isSelected = (selectedMapLocId === loc.id) || (appData.active_location && appData.active_location.id === loc.id);

      let color = '#14882e';
      let radius = 4.5;
      if (hasUncolBobble) {
        color = '#ffb82b'; // Gold/Amber for Bobblehead
        radius = 7.0;
      } else if (hasUncolOther) {
        color = '#22ff55'; // Bright Pip-Boy green for Magazine/Unique
        radius = 6.0;
      } else if (hasLocked) {
        color = '#ff5c5c'; // Red for locked Safe/Terminal remaining
        radius = 5.5;
      }

      if (isSelected) {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(sx, sy, radius + 4, 0, Math.PI * 2);
        ctx.stroke();
      }

      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(sx, sy, radius, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#021004';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      if (mapZoom >= 1.8 || hasUncolBobble || isSelected) {
        const prefix = hasUncolBobble ? '🎯 ' : (loc.remaining_count > 0 ? '⭐ ' : '📍 ');
        labelCandidates.push({
          id: loc.id,
          name: loc.name,
          displayTitle: `${prefix}${loc.name}`,
          sx: sx,
          sy: sy,
          color: isSelected ? '#ffffff' : color,
          isSelected: isSelected,
          priority: isSelected ? 95 : (hasUncolBobble ? 75 : 65),
          kind: 'location',
          raw: loc
        });
      }
    }
  }

  // 5b. Highlight all 10 Eddie Winter Tapes & Andrew Station bunker when Eddie Winter tab is selected
  if (currentFilter === 'eddie_winter' && appData?.eddie_winter) {
    const ew = appData.eddie_winter;
    for (const tape of ew.tapes) {
      const uv = worldToUV(tape.x, tape.y);
      const sx = originX + uv.u * side;
      const sy = originY + uv.v * side;
      if (sx < -40 || sx > W + 40 || sy < -40 || sy > H + 40) continue;

      const isCol = tape.collected;
      const r = isCol ? 6 : 8;

      ctx.strokeStyle = isCol ? '#22ff55' : '#ffb82b';
      ctx.lineWidth = isCol ? 1.5 : 2.5;
      ctx.beginPath();
      ctx.arc(sx, sy, r + 3, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = isCol ? 'rgba(34, 255, 85, 0.45)' : '#ffb82b';
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();

      labelCandidates.push({
        id: tape.id,
        name: tape.title,
        displayTitle: `${isCol ? '✓ ' : '📼 '}Tape #${tape.number}: ${tape.loc_name}`,
        sx: sx,
        sy: sy,
        color: isCol ? '#a8ffbe' : '#ffe8b3',
        isSelected: false,
        priority: 95,
        kind: 'eddie_tape',
        raw: tape
      });
    }

    if (ew.bunker) {
      const buv = worldToUV(ew.bunker.x, ew.bunker.y);
      const bsx = originX + buv.u * side;
      const bsy = originY + buv.v * side;
      if (bsx >= -40 && bsx <= W + 40 && bsy >= -40 && bsy <= H + 40) {
        ctx.strokeStyle = ew.ready ? '#22ff55' : '#ff9500';
        ctx.lineWidth = 3.0;
        ctx.beginPath();
        ctx.arc(bsx, bsy, 12, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = ew.ready ? '#22ff55' : '#ff9500';
        ctx.beginPath();
        ctx.arc(bsx, bsy, 7, 0, Math.PI * 2);
        ctx.fill();

        labelCandidates.push({
          id: 'eddie_bunker',
          name: ew.bunker.name,
          displayTitle: `${ew.ready ? '🗝️ ' : '🔒 '}Eddie's Bunker (Andrew Station)`,
          sx: bsx,
          sy: bsy,
          color: ew.ready ? '#ffffff' : '#ffd599',
          isSelected: true,
          priority: 98,
          kind: 'eddie_bunker',
          raw: ew.bunker
        });
      }
    }
  }

  // 6. Draw Player position + Radar distance rings (100m, 300m)
  const compMarker = appData?.companion?.player_marker;
  let pWx = null, pWy = null;
  if (compMarker && (compMarker.is_exterior || compMarker.cell_id === 'Commonwealth')) {
    pWx = compMarker.x;
    pWy = compMarker.y;
  } else if (appData?.player_coords && appData.player_coords.x !== null) {
    pWx = appData.player_coords.x;
    pWy = appData.player_coords.y;
  }

  if (pWx !== null && pWy !== null) {
    const puv = worldToUV(pWx, pWy);
    const px = originX + puv.u * side;
    const py = originY + puv.v * side;

    const r100 = (7000.0 / WORLD_SPAN_X) * side;
    const r300 = (21000.0 / WORLD_SPAN_X) * side;

    ctx.strokeStyle = 'rgba(72, 209, 255, 0.35)';
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.arc(px, py, r100, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(px, py, r300, 0, Math.PI * 2); ctx.stroke();
    ctx.setLineDash([]);

    if (r100 > 18) {
      ctx.font = '10px Consolas, monospace';
      ctx.fillStyle = 'rgba(72, 209, 255, 0.75)';
      ctx.fillText('100m', px + 4, py - r100 + 11);
      ctx.fillText('300m', px + 4, py - r300 + 11);
    }

    const heading = (compMarker && typeof compMarker.heading === 'number') ? compMarker.heading : null;

    if (heading !== null && heading !== undefined) {
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate((heading * Math.PI) / 180);

      // Vision cone
      const coneGrad = ctx.createRadialGradient(0, 0, 3, 0, -35, 45);
      coneGrad.addColorStop(0, 'rgba(72, 209, 255, 0.45)');
      coneGrad.addColorStop(0.6, 'rgba(72, 209, 255, 0.12)');
      coneGrad.addColorStop(1, 'rgba(72, 209, 255, 0)');
      ctx.fillStyle = coneGrad;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 45, -Math.PI / 2 - 0.42, -Math.PI / 2 + 0.42);
      ctx.closePath();
      ctx.fill();

      // Directional Pip-Boy Chevron
      ctx.beginPath();
      ctx.moveTo(0, -15);
      ctx.lineTo(10, 10);
      ctx.lineTo(0, 3);
      ctx.lineTo(-10, 10);
      ctx.closePath();
      ctx.fillStyle = '#48d1ff';
      ctx.shadowColor = '#48d1ff';
      ctx.shadowBlur = 10;
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(0, 0, 2.5, 0, Math.PI * 2);
      ctx.fillStyle = '#ffffff';
      ctx.fill();
      ctx.restore();
    } else {
      ctx.fillStyle = '#48d1ff';
      ctx.beginPath();
      ctx.arc(px, py, 7, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    const pname = appData?.latest_save?.player_name || 'DU';
    labelCandidates.push({
      id: 'player',
      name: pname,
      displayTitle: `🎯 ${pname} (You)`,
      sx: px,
      sy: py,
      color: '#48d1ff',
      isSelected: false,
      priority: 100,
      kind: 'player',
      raw: null
    });
  }

  // 7. Spatial Clustering & Hover Explosion (Spiderifier)
  const clusters = [];
  const visited = new Set();
  const CLUSTER_THRESH = 42; // Proximity threshold in screen pixels

  for (let i = 0; i < labelCandidates.length; i++) {
    if (visited.has(i)) continue;
    const cluster = [labelCandidates[i]];
    visited.add(i);

    for (let j = i + 1; j < labelCandidates.length; j++) {
      if (visited.has(j)) continue;
      const cand = labelCandidates[j];
      const isClose = cluster.some(m => Math.hypot(m.sx - cand.sx, m.sy - cand.sy) < CLUSTER_THRESH);
      if (isClose) {
        cluster.push(cand);
        visited.add(j);
      }
    }
    cluster.sort((a, b) => b.priority - a.priority);
    clusters.push(cluster);
  }

  let anyHovered = false;
  let newActiveKey = null;
  const isActivelyDragging = (isDraggingMap && dragMoved);

  for (const cluster of clusters) {
    const cx = cluster.reduce((sum, m) => sum + m.sx, 0) / cluster.length;
    const cy = cluster.reduce((sum, m) => sum + m.sy, 0) / cluster.length;
    const clusterKey = cluster.map(m => m.id).sort().join('|');

    if (cluster.length === 1) {
      // Single uncrowded marker
      const item = cluster[0];
      ctx.font = item.isSelected ? 'bold 12px Consolas, monospace' : '11px Consolas, monospace';
      const tw = ctx.measureText(item.displayTitle).width;
      const pillW = tw + 14;
      const pillH = 20;
      const pillX = item.sx + 8;
      const pillY = item.sy - 10;
      const pad = 5;

      const isSingleHovered = (!isActivelyDragging && mouseMapX !== null && mouseMapY !== null &&
        ((mouseMapX >= pillX - pad && mouseMapX <= pillX + pillW + pad &&
          mouseMapY >= pillY - pad && mouseMapY <= pillY + pillH + pad) ||
         Math.hypot(mouseMapX - item.sx, mouseMapY - item.sy) < 16));

      if (isSingleHovered) anyHovered = true;

      drawPill(
        ctx,
        pillX,
        pillY,
        pillW,
        pillH,
        isSingleHovered ? 'rgba(8, 44, 20, 0.98)' : 'rgba(2, 14, 6, 0.90)',
        (item.isSelected || isSingleHovered) ? '#ffffff' : (item.color || 'rgba(34, 255, 85, 0.4)'),
        (item.isSelected || isSingleHovered) ? 2.2 : 1
      );
      ctx.fillStyle = (item.isSelected || isSingleHovered) ? '#ffffff' : item.color;
      ctx.fillText(item.displayTitle, pillX + 7, pillY + 14);

      hoveredSpiderItems.push({
        item: item,
        x: pillX,
        y: pillY,
        w: pillW,
        h: pillH
      });

    } else {
      // Cluster with multiple markers (Spiderifier)
      const N = cluster.length;
      const R = Math.max(62, 36 + N * 20);
      const distToCenter = (mouseMapX !== null && mouseMapY !== null) ? Math.hypot(mouseMapX - cx, mouseMapY - cy) : 999999;

      // 1. Precalculate geometry of all fanned-out exploded pills
      const pills = [];
      for (let k = 0; k < N; k++) {
        const item = cluster[k];
        const angle = (k / N) * 2 * Math.PI - Math.PI / 2;
        let fx = cx + Math.cos(angle) * R;
        let fy = cy + Math.sin(angle) * R;

        ctx.font = 'bold 11px Consolas, monospace';
        const tw = ctx.measureText(item.displayTitle).width;
        const pillW = tw + 18;
        const pillH = 22;

        fx = Math.max(pillW / 2 + 10, Math.min(W - pillW / 2 - 10, fx));
        fy = Math.max(pillH / 2 + 10, Math.min(H - pillH / 2 - 10, fy));

        const pillX = fx - pillW / 2;
        const pillY = fy - pillH / 2;
        pills.push({ item, angle, fx, fy, pillX, pillY, pillW, pillH });
      }

      // 2. Geometry of collapsed state (top item label + badge)
      const topItem = cluster[0];
      ctx.font = topItem.isSelected ? 'bold 12px Consolas, monospace' : '11px Consolas, monospace';
      const topTw = ctx.measureText(topItem.displayTitle).width;
      const topPillW = topTw + 12;
      const topPillH = 18;
      const topPillX = topItem.sx + 8;
      const topPillY = topItem.sy - 9;
      const badgeText = `+${cluster.length - 1} ✦`;
      ctx.font = 'bold 10px Consolas, monospace';
      const bw = ctx.measureText(badgeText).width + 10;
      const bx = topPillX + topPillW + 4;
      const by = topPillY;

      // 3. Hover detection zones
      const mouseNearCenter = (mouseMapX !== null && mouseMapY !== null) && (distToCenter < 52);
      const mouseNearOrigin = (mouseMapX !== null && mouseMapY !== null) &&
        cluster.some(m => Math.hypot(mouseMapX - m.sx, mouseMapY - m.sy) < 42);
      const mouseOverCollapsed = (mouseMapX !== null && mouseMapY !== null) &&
        (mouseMapX >= topPillX - 6 && mouseMapX <= bx + bw + 8 &&
         mouseMapY >= topPillY - 6 && mouseMapY <= topPillY + topPillH + 6);

      // Mouse is over or near ANY of the exploded pills (with a generous 28px safety halo!)
      const mouseOverAnyPill = (mouseMapX !== null && mouseMapY !== null) &&
        pills.some(p => mouseMapX >= p.pillX - 28 && mouseMapX <= p.pillX + p.pillW + 28 &&
                        mouseMapY >= p.pillY - 28 && mouseMapY <= p.pillY + p.pillH + 28);

      const mouseInsideClusterCircle = (mouseMapX !== null && mouseMapY !== null) && (distToCenter <= R + 55);

      let isExploded = false;
      if (!isActivelyDragging) {
        if (activeSpiderClusterKey === clusterKey) {
          // Already exploded: KEEP OPEN as long as mouse is in the cluster circle, near origins, OR over/near ANY pill!
          if (mouseInsideClusterCircle || mouseNearOrigin || mouseOverAnyPill) {
            isExploded = true;
            newActiveKey = clusterKey;
          }
        } else if (!newActiveKey) {
          // Explode when user moves toward center, any marker dot, or the collapsed label/badge
          if (mouseNearCenter || mouseNearOrigin || mouseOverCollapsed) {
            isExploded = true;
            newActiveKey = clusterKey;
          }
        }
      }

      if (isExploded) {
        // 💥 CLUSTER EXPLOSION (Spiderifier) 💥
        // Faint glowing boundary circle around the cluster
        ctx.save();
        ctx.strokeStyle = 'rgba(34, 255, 85, 0.35)';
        ctx.lineWidth = 1.2;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.arc(cx, cy, R + 14, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.restore();

        for (const p of pills) {
          const pad = 5;
          const isThisPillHovered = (!isActivelyDragging && mouseMapX !== null && mouseMapY !== null &&
            mouseMapX >= p.pillX - pad && mouseMapX <= p.pillX + p.pillW + pad &&
            mouseMapY >= p.pillY - pad && mouseMapY <= p.pillY + p.pillH + pad);

          if (isThisPillHovered) {
            anyHovered = true;
            newActiveKey = clusterKey; // Unconditionally keep cluster alive while hovering on any pill!
          }

          // Spider connecting line
          ctx.save();
          ctx.strokeStyle = isThisPillHovered ? '#ffffff' : (p.item.color || '#22ff55');
          ctx.lineWidth = isThisPillHovered ? 2.5 : 1.4;
          ctx.setLineDash(isThisPillHovered ? [] : [3, 3]);
          ctx.beginPath();
          ctx.moveTo(p.item.sx, p.item.sy);
          ctx.lineTo(p.fx, p.fy);
          ctx.stroke();
          ctx.restore();

          // Origin anchor dot
          ctx.fillStyle = isThisPillHovered ? '#ffffff' : p.item.color;
          ctx.beginPath();
          ctx.arc(p.item.sx, p.item.sy, isThisPillHovered ? 4.8 : 3.2, 0, Math.PI * 2);
          ctx.fill();

          // Draw the full text box (pill)
          drawPill(
            ctx,
            p.pillX,
            p.pillY,
            p.pillW,
            p.pillH,
            isThisPillHovered ? 'rgba(10, 52, 24, 0.98)' : 'rgba(3, 16, 7, 0.92)',
            isThisPillHovered ? '#ffffff' : (p.item.isSelected ? '#ffffff' : p.item.color),
            isThisPillHovered ? 2.5 : (p.item.isSelected ? 2 : 1.2)
          );

          ctx.fillStyle = isThisPillHovered ? '#ffffff' : p.item.color;
          ctx.fillText(p.item.displayTitle, p.pillX + 8, p.pillY + 15);

          hoveredSpiderItems.push({
            item: p.item,
            x: p.pillX,
            y: p.pillY,
            w: p.pillW,
            h: p.pillH
          });
        }

      } else {
        // 💤 CROWDED BUT NOT HOVERED
        if (mouseOverCollapsed) anyHovered = true;

        drawPill(ctx, topPillX, topPillY, topPillW, topPillH, 'rgba(2, 14, 6, 0.90)', topItem.isSelected ? '#ffffff' : (topItem.color || 'rgba(34, 255, 85, 0.4)'), topItem.isSelected ? 2 : 1);
        ctx.fillStyle = topItem.isSelected ? '#ffffff' : topItem.color;
        ctx.fillText(topItem.displayTitle, topPillX + 6, topPillY + 13);

        drawPill(ctx, bx, by, bw, topPillH, mouseOverCollapsed ? 'rgba(255, 184, 43, 0.40)' : 'rgba(255, 184, 43, 0.20)', 'rgba(255, 184, 43, 0.85)', mouseOverCollapsed ? 2 : 1);
        ctx.fillStyle = '#ffb82b';
        ctx.fillText(badgeText, bx + 5, by + 12);

        hoveredSpiderItems.push({
          item: topItem,
          x: topPillX,
          y: topPillY,
          w: topPillW + 4 + bw,
          h: topPillH
        });
      }
    }
  }

  activeSpiderClusterKey = newActiveKey;
  canvas.style.cursor = isActivelyDragging ? 'grabbing' : (anyHovered ? 'pointer' : 'grab');
}

function initMapInteractions() {
  const canvas = document.getElementById('pipboyMapCanvas');
  if (!canvas) return;

  let isPinching = false;
  let startPinchDist = 0;
  let startPinchZoom = 1.0;

  let clickedSpiderPill = null;

  function onPointerDown(x, y) {
    if (isPinching) return;
    isDraggingMap = true;
    dragMoved = false;
    dragStartX = x;
    dragStartY = y;

    const rect = canvas.getBoundingClientRect();
    const cx = (x - rect.left) * (canvas.width / rect.width);
    const cy = (y - rect.top) * (canvas.height / rect.height);

    clickedSpiderPill = null;
    if (hoveredSpiderItems && hoveredSpiderItems.length > 0) {
      for (const sp of hoveredSpiderItems) {
        const pad = 6;
        if (cx >= sp.x - pad && cx <= sp.x + sp.w + pad && cy >= sp.y - pad && cy <= sp.y + sp.h + pad) {
          clickedSpiderPill = sp;
          break;
        }
      }
    }
  }
  function onPointerMove(x, y) {
    if (isPinching || !isDraggingMap) return;
    const dx = x - dragStartX;
    const dy = y - dragStartY;
    if (Math.hypot(dx, dy) > 5) {
      dragMoved = true;
      clickedSpiderPill = null;
    }
    const side = Math.min(canvas.width, canvas.height) * mapZoom;
    mapCenterU = Math.max(0.0, Math.min(1.0, mapCenterU - dx / side));
    mapCenterV = Math.max(0.0, Math.min(1.0, mapCenterV - dy / side));
    dragStartX = x;
    dragStartY = y;
    drawPipboyMap();
  }
  function onPointerUp(x, y) {
    if (isPinching) return;
    if (!isDraggingMap) return;
    const wasDragging = dragMoved;
    isDraggingMap = false;
    dragMoved = false;

    if (!wasDragging && appData) {
      const rect = canvas.getBoundingClientRect();
      const cx = (x - rect.left) * (canvas.width / rect.width);
      const cy = (y - rect.top) * (canvas.height / rect.height);

      // Check if user clicked on one of the exploded/spiderified items first!
      let targetItem = clickedSpiderPill ? clickedSpiderPill.item : null;
      if (!targetItem && hoveredSpiderItems && hoveredSpiderItems.length > 0) {
        for (const sp of hoveredSpiderItems) {
          const pad = 6;
          if (cx >= sp.x - pad && cx <= sp.x + sp.w + pad && cy >= sp.y - pad && cy <= sp.y + sp.h + pad) {
            targetItem = sp.item;
            break;
          }
        }
      }

      if (targetItem) {
        if (targetItem.id === 'player') {
          centerOnPlayer(3.2);
          return;
        } else if (targetItem.id) {
          selectedMapLocId = targetItem.id;
          renderActiveDungeon();
          drawPipboyMap();
          return;
        }
      }

      const W = canvas.width, H = canvas.height;
      const side = Math.min(W, H) * mapZoom;
      const originX = W / 2 - mapCenterU * side;
      const originY = H / 2 - mapCenterV * side;

      let bestLoc = null;
      let bestDist = 26;

      // 1. Check collectible locations first
      if (appData.locations) {
        for (const loc of appData.locations) {
          if (!loc.coords) continue;
          const uv = worldToUV(loc.coords.x, loc.coords.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = loc;
          }
        }
      }

      // Check Unmarked Secrets
      if (!bestLoc && showUnmarkedSecrets && appData.unmarked_secrets) {
        for (const sec of appData.unmarked_secrets) {
          const uv = worldToUV(sec.x, sec.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = sec;
          }
        }
      }

      // Check settlements
      if (!bestLoc && appData.settlements) {
        for (const st of appData.settlements) {
          if (!st.owned && !showAllSettlements) continue;
          const uv = worldToUV(st.x, st.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = st;
          }
        }
      }

      // 2. Check all 314 POIs
      if (!bestLoc && appData.all_pois) {
        for (const poi of appData.all_pois) {
          if (!poi.coords) continue;
          const uv = worldToUV(poi.coords.x, poi.coords.y);
          const sx = originX + uv.u * side;
          const sy = originY + uv.v * side;
          const d = Math.hypot(cx - sx, cy - sy);
          if (d < bestDist) {
            bestDist = d;
            bestLoc = poi;
          }
        }
      }

      if (bestLoc) {
        selectedMapLocId = bestLoc.id || bestLoc.name;
        renderActiveDungeon();
        drawPipboyMap();
      }
    }
  }

  canvas.addEventListener('mousedown', e => onPointerDown(e.clientX, e.clientY));
  canvas.addEventListener('mousemove', e => {
    const rect = canvas.getBoundingClientRect();
    mouseMapX = (e.clientX - rect.left) * (canvas.width / rect.width);
    mouseMapY = (e.clientY - rect.top) * (canvas.height / rect.height);
    if (!isDraggingMap || !dragMoved) {
      drawPipboyMap();
    }
  });
  canvas.addEventListener('mouseleave', () => {
    activeSpiderClusterKey = null;
    mouseMapX = null;
    mouseMapY = null;
    drawPipboyMap();
  });
  window.addEventListener('mousemove', e => onPointerMove(e.clientX, e.clientY));
  window.addEventListener('mouseup', e => onPointerUp(e.clientX, e.clientY));

  // Touch support: 1-finger drag/pan & 2-finger pinch-to-zoom for tablet/mobile
  canvas.addEventListener('touchstart', e => {
    if (e.touches.length === 2) {
      e.preventDefault();
      isPinching = true;
      isDraggingMap = false;
      const t0 = e.touches[0];
      const t1 = e.touches[1];
      startPinchDist = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
      startPinchZoom = mapZoom;
    } else if (e.touches.length === 1 && !isPinching) {
      onPointerDown(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, {passive: false});

  canvas.addEventListener('touchmove', e => {
    if (e.touches.length === 2 && isPinching) {
      e.preventDefault();
      const t0 = e.touches[0];
      const t1 = e.touches[1];
      const currentDist = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
      if (startPinchDist > 5) {
        dragMoved = true;
        const scale = currentDist / startPinchDist;
        const newZoom = Math.max(1.0, Math.min(45.0, startPinchZoom * scale));

        const rect = canvas.getBoundingClientRect();
        const midX = (t0.clientX + t1.clientX) / 2 - rect.left;
        const midY = (t0.clientY + t1.clientY) / 2 - rect.top;
        const W = canvas.width, H = canvas.height;
        const oldSide = Math.min(W, H) * mapZoom;
        const newSide = Math.min(W, H) * newZoom;

        const uAtMid = mapCenterU + (midX - W / 2) / oldSide;
        const vAtMid = mapCenterV + (midY - H / 2) / oldSide;

        mapZoom = newZoom;
        mapCenterU = Math.max(0.0, Math.min(1.0, uAtMid - (midX - W / 2) / newSide));
        mapCenterV = Math.max(0.0, Math.min(1.0, vAtMid - (midY - H / 2) / newSide));

        drawPipboyMap();
      }
    } else if (e.touches.length === 1 && !isPinching) {
      e.preventDefault();
      onPointerMove(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, {passive: false});

  canvas.addEventListener('touchend', e => {
    if (isPinching) {
      if (e.touches.length < 2) {
        isPinching = false;
        dragMoved = true; // prevents firing click/select on release
      }
      return;
    }
    const t = e.changedTouches[0];
    if (t) onPointerUp(t.clientX, t.clientY);
  });

  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.25 : 0.8;
    const newZoom = Math.max(1.0, Math.min(45.0, mapZoom * factor));
    if (newZoom === mapZoom) return;

    const rect = canvas.getBoundingClientRect();
    const mouseSx = (e.clientX - rect.left) * (canvas.width / rect.width);
    const mouseSy = (e.clientY - rect.top) * (canvas.height / rect.height);
    const W = canvas.width, H = canvas.height;
    const oldSide = Math.min(W, H) * mapZoom;
    const newSide = Math.min(W, H) * newZoom;

    const uAtMid = mapCenterU + (mouseSx - W / 2) / oldSide;
    const vAtMid = mapCenterV + (mouseSy - H / 2) / oldSide;

    mapZoom = newZoom;
    mapCenterU = Math.max(0.0, Math.min(1.0, uAtMid - (mouseSx - W / 2) / newSide));
    mapCenterV = Math.max(0.0, Math.min(1.0, vAtMid - (mouseSy - H / 2) / newSide));

    drawPipboyMap();
  }, {passive: false});
}
window.addEventListener('DOMContentLoaded', () => {
  initMapInteractions();
  updateVoiceUI();
});
window.addEventListener('resize', drawPipboyMap);

function initAudioContextOnUserGesture() {
  try {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!audioCtx) audioCtx = new AudioContext();
    if (audioCtx.state === 'suspended') audioCtx.resume();
  } catch (e) {}
}

function updateVoiceUI() {
  const isVoiceOn = voiceAlertsEnabled && !chimeOnlyEnabled;

  const hBtn = document.getElementById('headerVoiceToggle');
  const hIcon = document.getElementById('headerVoiceIcon');
  const hText = document.getElementById('headerVoiceText');
  if (hBtn) {
    hBtn.className = voiceAlertsEnabled ? 'voice-badge-btn on' : 'voice-badge-btn off';
  }
  if (hIcon) hIcon.textContent = voiceAlertsEnabled ? (chimeOnlyEnabled ? '🔔' : '🔊') : '🔇';
  if (hText) hText.textContent = voiceAlertsEnabled ? (chimeOnlyEnabled ? 'Chime Only' : 'Voice: ON') : 'Voice: MUTED';

  const card = document.getElementById('voiceControlCard');
  if (card) {
    card.className = voiceAlertsEnabled ? 'voice-control-card' : 'voice-control-card muted';
  }
  const btn = document.getElementById('btnVoiceToggle');
  const bIcon = document.getElementById('btnVoiceIcon');
  const bText = document.getElementById('btnVoiceText');
  if (btn) {
    btn.className = voiceAlertsEnabled ? 'voice-badge-btn on' : 'voice-badge-btn off';
  }
  if (bIcon) bIcon.textContent = voiceAlertsEnabled ? (chimeOnlyEnabled ? '🔔' : '🔊') : '🔇';
  if (bText) {
    bText.textContent = voiceAlertsEnabled
      ? (chimeOnlyEnabled ? 'Dungeon Alert: CHIME ONLY (Voice Muted)' : 'Dungeon Voice: ACTIVE / ON (Talking)')
      : 'Dungeon Voice: MUTED / OFF (Silent)';
  }

  const slider = document.getElementById('voiceVolSlider');
  if (slider) slider.value = voiceVolume;
  const volDisp = document.getElementById('voiceVolDisplay');
  if (volDisp) volDisp.textContent = Math.round(voiceVolume * 100) + '%';

  const chkChime = document.getElementById('chkChimeOnly');
  if (chkChime) chkChime.checked = chimeOnlyEnabled;
}

function toggleVoiceAlerts() {
  initAudioContextOnUserGesture();
  voiceAlertsEnabled = !voiceAlertsEnabled;
  audioArmed = voiceAlertsEnabled;
  try {
    localStorage.setItem('pipboy_voice_alerts', voiceAlertsEnabled ? '1' : '0');
  } catch (e) {}
  if (!voiceAlertsEnabled) {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  } else {
    playPipBoyChime();
    if (!chimeOnlyEnabled) {
      speakSwedish('Voice alerts enabled', true);
    }
  }
  updateVoiceUI();
}

function toggleChimeOnly(val) {
  chimeOnlyEnabled = !!val;
  try {
    localStorage.setItem('pipboy_chime_only', chimeOnlyEnabled ? '1' : '0');
  } catch (e) {}
  if (chimeOnlyEnabled && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
  updateVoiceUI();
}

function updateVoiceVolume(val) {
  voiceVolume = parseFloat(val) || 0.30;
  try {
    localStorage.setItem('pipboy_voice_volume', voiceVolume.toString());
  } catch (e) {}
  const volDisp = document.getElementById('voiceVolDisplay');
  if (volDisp) volDisp.textContent = Math.round(voiceVolume * 100) + '%';
}

function enableTabletAudio() {
  toggleVoiceAlerts();
}

function playPipBoyChime() {
  initAudioContextOnUserGesture();
  if (!audioCtx) return;
  try {
    const now = audioCtx.currentTime;
    const notes = [587.33, 880.0, 1174.66];
    notes.forEach((freq, idx) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + idx * 0.11);
      gain.gain.setValueAtTime(0.18 * voiceVolume, now + idx * 0.11);
      gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.11 + 0.35);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now + idx * 0.11);
      osc.stop(now + idx * 0.11 + 0.36);
    });
  } catch (e) {}
}

function speakSwedish(text, force = false) {
  if (!('speechSynthesis' in window)) return;
  // If voice is muted or chime only is selected, silence immediately unless explicitly forced by button click
  if (!force && (!voiceAlertsEnabled || chimeOnlyEnabled)) {
    window.speechSynthesis.cancel();
    return;
  }
  try {
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'en-US';
    utter.volume = Math.max(0.05, Math.min(1.0, voiceVolume));
    utter.rate = 0.96; // Calmer, less frantic

    const voices = window.speechSynthesis.getVoices();
    if (voices && voices.length > 0) {
      const preferred = voices.find(v => v.lang.startsWith('en') && (v.name.includes('Natural') || v.name.includes('Online') || v.name.includes('Google') || v.name.includes('David') || v.name.includes('George')));
      if (preferred) utter.voice = preferred;
    }

    window.speechSynthesis.speak(utter);
  } catch (e) {}
}

async function simulateAlert(locId) {
  initAudioContextOnUserGesture();
  await fetch('/api/simulate', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({loc_id: locId || null})
  });
  await fetchStatus();
}

function badgeForType(t) {
  if (t === 'bobblehead') return '<span class="badge badge-bobblehead">Bobblehead</span>';
  if (t === 'magazine') return '<span class="badge badge-magazine">Magazine</span>';
  if (t === 'unique') return '<span class="badge badge-unique">Unique Weapon/Gear</span>';
  if (t === 'power_armor') return '<span class="badge badge-power_armor">Power Armor</span>';
  if (t === 'holotape') return '<span class="badge" style="background:#ffb82b22; border:1px solid #ffb82b; color:#ffb82b;">📼 Eddie Winter Holotape</span>';
  return '<span class="badge badge-special">Bonus</span>';
}

function renderItemCard(item) {
  const colClass = item.collected ? 'item-card collected' : 'item-card';
  const checkMark = item.collected ? '✓' : '';
  return `
    <div class="${colClass}" onclick="toggleCollectible('${item.id}')">
      <div class="check-box">${checkMark}</div>
      <div style="flex:1;">
        <div class="item-title">${badgeForType(item.type)} ${item.title}</div>
        <div class="item-effect">⚡ ${item.effect}</div>
        <div class="item-where">📍 <b>Location:</b> ${item.where}</div>
      </div>
    </div>
  `;
}

function renderLocksBar(locks) {
  if (!locks || locks.length === 0) return '';
  const chips = locks.map(lk => {
    const icon = lk.kind === 'Terminal' ? '💻' : (lk.kind === 'Door' ? '🚪' : '🔒');
    const cls = 'lock-chip' + (lk.level === 'Master' ? ' master' : '') + (lk.unlocked ? ' unlocked' : '');
    const status = lk.unlocked ? ' (Unlocked ✓)' : '';
    return `<span class="${cls}">${icon} <b>${lk.level}</b>: ${lk.name}${status}</span>`;
  }).join('');
  return `<div class="locks-bar"><span style="font-size:0.78rem; color:#9effb5; align-self:center;">Advanced locks/terminals:</span> ${chips}</div>`;
}

async function toggleCollectible(itemId) {
  const charName = appData?.latest_save?.player_name || 'Daisy';
  await fetch('/api/toggle', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({character: charName, item_id: itemId})
  });
  await fetchStatus();
}

async function saveSettings() {
  const ntfy_enabled = document.getElementById('chkNtfy').checked;
  const ntfy_topic = document.getElementById('txtNtfyTopic').value.trim();
  const pc_beep_enabled = document.getElementById('chkPcBeep').checked;
  const target_host = document.getElementById('txtTargetHost') ? document.getElementById('txtTargetHost').value.trim() : '127.0.0.1';
  await fetch('/api/settings', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ntfy_enabled, ntfy_topic, pc_beep_enabled, target_host})
  });
}

async function connectTargetHost() {
  const host = document.getElementById('txtTargetHost').value.trim();
  if (!host) return;
  const pill = document.getElementById('connStatusPill');
  if (pill) {
    pill.innerText = `Connecting to ${host}...`;
    pill.style.color = '#ffb82b';
    pill.style.borderColor = '#ffb82b';
    pill.style.background = 'rgba(255,184,43,0.12)';
  }
  await fetch('/api/companion/connect', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({host})
  });
  await fetchStatus();
}

function setHostPreset(ip) {
  const input = document.getElementById('txtTargetHost');
  if (input) {
    input.value = ip;
    connectTargetHost();
  }
}

async function discoverConsoles() {
  const resEl = document.getElementById('discoverResult');
  if (resEl) resEl.innerText = 'Searching LAN for Fallout 4 games (UDP 28000)...';
  try {
    const res = await fetch('/api/companion/discover', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({timeout: 2.5})});
    const data = await res.json();
    if (data.consoles && data.consoles.length > 0) {
      const c = data.consoles[0];
      const foundIp = c.ip;
      const mName = c.machine_type || c.machine_name || 'Console';
      if (resEl) resEl.innerText = `✨ Found ${mName} at ${foundIp}! Connecting...`;
      setHostPreset(foundIp);
    } else {
      if (resEl) resEl.innerText = '⚪ No console found via UDP. Enter PlayStation IP manually!';
    }
  } catch (err) {
    if (resEl) resEl.innerText = 'Discovery error: ' + err.message;
  }
}

function jumpToTab(tabId, filterName) {
  const tab = document.getElementById(tabId);
  if (tab) {
    const panel = tab.closest('.panel');
    if (panel && panel.classList.contains('collapsed')) {
      panel.classList.remove('collapsed');
      if (typeof saveCollapsedState === 'function') saveCollapsedState();
      if (typeof updateCollapseAllButton === 'function') updateCollapseAllButton();
    }
    setFilter(filterName);
    tab.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

function setFilter(f) {
  currentFilter = f;
  const tabs = {
    'uncollected': 'tabUncollected',
    'advisor_safe': 'tabAdvisorSafe',
    'advisor_wait': 'tabAdvisorWait',
    'advisor_active': 'tabAdvisorActive',
    'advisor_local': 'tabAdvisorLocal',
    'blueprints': 'tabBlueprints',
    'unmarked_secrets': 'tabUnmarkedSecrets',
    'power_armor': 'tabPowerArmor',
    'poi_lore': 'tabPoiLore',
    'locks': 'tabLocks',
    'bobblehead': 'tabBobble',
    'eddie_winter': 'tabEddieWinter',
    'companions': 'tabCompanions',
    'all': 'tabAll'
  };
  Object.keys(tabs).forEach(k => {
    const el = document.getElementById(tabs[k]);
    if (el) el.className = (k === f) ? 'armed' : '';
  });
  renderLocationsList();
}

function renderSettlementsList() {
  if (!appData || !appData.settlements) return;
  const listEl = document.getElementById('settlementsList');
  const sumEl = document.getElementById('settlementSummary');

  const owned = appData.settlements.filter(s => s.owned);
  const totalPop = owned.reduce((acc, s) => acc + (s.population || 0), 0);
  const totalUnassigned = owned.reduce((acc, s) => acc + (s.unassigned || 0), 0);
  if (sumEl) {
    sumEl.innerText = `Owned: ${owned.length} / ${appData.settlements.length} • Settlers: ${totalPop} (${totalUnassigned} unassigned)`;
  }

  const visible = showAllSettlements ? appData.settlements : owned;
  if (visible.length === 0) {
    listEl.innerHTML = '<div style="padding:10px; color:#9effb5;">No owned settlements found in save file yet.</div>';
    return;
  }

  listEl.innerHTML = visible.map(st => {
    const distBadge = (st.dist_m !== null && st.dist_m !== undefined)
      ? `<span class="dist-pill" style="font-size:0.75rem; padding:2px 6px;">🧭 ${st.dist_m} m ${st.direction || ''}</span>`
      : '';
    if (!st.owned) {
      return `
        <div style="border:1px dashed var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(4,14,6,0.4); opacity:0.65;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <b>🏠 ${st.name}</b>
            <div style="display:flex; gap:6px; align-items:center;">
              ${distBadge}
              <button style="padding:3px 7px; font-size:0.72rem;" onclick="centerOnCoords(${st.x}, ${st.y}, 3.6)">🗺️ Map</button>
            </div>
          </div>
          <div style="font-size:0.8rem; color:#88cc99; margin-top:4px;">Unclaimed settlement</div>
        </div>
      `;
    }

    const hasWarn = st.warnings && st.warnings.length > 0;
    const borderCol = hasWarn ? 'var(--pip-amber)' : 'var(--pip-green)';
    const trendArrow = st.happiness_target > st.happiness ? `📈 → ${st.happiness_target}%` : (st.happiness_target < st.happiness ? `📉 → ${st.happiness_target}%` : `• Target ${st.happiness_target}%`);
    const warnHtml = hasWarn
      ? `<div style="margin-top:7px; display:flex; flex-wrap:wrap; gap:5px;">` +
        st.warnings.map(w => `<span style="background:rgba(255,92,92,0.2); border:1px solid var(--pip-red); color:#ff9e9e; font-size:0.75rem; padding:2px 6px; border-radius:4px; font-weight:bold;">⚠️ ${w}</span>`).join('') +
        `</div>`
      : `<div style="margin-top:6px; font-size:0.76rem; color:#77ff99;">✓ All basic needs met</div>`;

    return `
      <div style="border:1.5px solid ${borderCol}; border-radius:6px; padding:10px; background:rgba(8,26,11,0.78);">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; border-bottom:1px dotted rgba(34,255,85,0.25); padding-bottom:6px;">
          <div style="font-weight:bold; font-size:0.98rem;">🏠 ${st.name}</div>
          <div style="display:flex; gap:5px; align-items:center;">
            ${distBadge}
            <button style="padding:3px 7px; font-size:0.72rem;" onclick="centerOnCoords(${st.x}, ${st.y}, 3.6)">🗺️ Map</button>
          </div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:6px; margin-top:8px; font-size:0.83rem;">
          <div>👥 <b>Pop:</b> ${st.population} ${st.unassigned > 0 ? `<span style="color:var(--pip-amber);">(${st.unassigned} unassigned)</span>` : ''}</div>
          <div>😊 <b>Happiness:</b> ${st.happiness}% <span style="font-size:0.74rem; color:#9effb5;">(${trendArrow})</span></div>
          <div>🛏️ <b>Beds:</b> <span style="color:${st.beds < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.beds}</span></div>
          <div>🌽 <b>Food:</b> <span style="color:${st.food < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.food}</span></div>
          <div>💧 <b>Water:</b> <span style="color:${st.water < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.water}</span></div>
          <div>🛡️ <b>Defense:</b> <span style="color:${st.safety < st.population ? 'var(--pip-red)' : 'var(--pip-green)'};">${st.safety}</span></div>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:5px; font-size:0.78rem; color:#9effb5;">
          <span>⚡ Power: ${st.power}</span>
          <span>📻 Recruitment Beacon: ${st.radio > 0 ? 'ON 📡' : 'OFF'}</span>
        </div>
        ${warnHtml}
      </div>
    `;
  }).join('');
}

function readPoiLore(locId) {
  if (!audioArmed) enableTabletAudio();
  let loc = (appData?.locations || []).find(l => l.id === locId);
  if (!loc && appData?.all_pois) {
    loc = appData.all_pois.find(p => p.id === locId || `poi_${p.refr_fid}` === locId);
  }
  if (!loc) return;
  const parts = [loc.name];
  if (loc.category) parts.push(`Category: ${loc.category}`);
  if (loc.threat) parts.push(`Threat level: ${loc.threat}`);
  if (loc.enemies) parts.push(`Enemies: ${loc.enemies}`);
  if (loc.lore) parts.push(loc.lore);
  if (loc.items && loc.items.length > 0) {
    const uncol = loc.items.filter(i => !i.collected);
    if (uncol.length > 0) {
      parts.push(`There are ${uncol.length} valuable items to collect here.`);
    }
  }
  speakSwedish(parts.join('. '), true);
}

function renderActiveDungeon() {
  const container = document.getElementById('activeItemsContainer');
  const titleEl = document.getElementById('activeTitle');
  const regionEl = document.getElementById('activeRegion');

  let loc = null;
  if (selectedMapLocId) {
    if (appData?.locations) {
      loc = appData.locations.find(l => l.id === selectedMapLocId) || null;
    }
    if (!loc && appData?.all_pois) {
      loc = appData.all_pois.find(p => p.id === selectedMapLocId || `poi_${p.refr_fid}` === selectedMapLocId) || null;
    }
    if (!loc && appData?.unmarked_secrets) {
      loc = appData.unmarked_secrets.find(s => s.id === selectedMapLocId) || null;
    }
    if (!loc && appData?.settlements) {
      loc = appData.settlements.find(s => s.id === selectedMapLocId || s.name === selectedMapLocId) || null;
    }
  }
  if (!loc) {
    loc = appData?.active_location;
  }

  if (!loc) {
    titleEl.innerText = '📍 NO LOCATION SELECTED YET';
    regionEl.innerText = '';
    container.innerHTML = '<div style="color:#9effb5;">Step through any door in-game or <b>tap any marker on the map below</b> to inspect field notes, history, enemies, locks, and collectibles!</div>';
    return;
  }

  const distTxt = (loc.dist_m !== null && loc.dist_m !== undefined) ? ` • 🧭 ${loc.dist_m} m ${loc.direction || ''}` : '';
  const remCount = (loc.remaining_count !== undefined) ? loc.remaining_count : 0;
  titleEl.innerText = `📍 ${loc.name} ${remCount > 0 ? `(${remCount} left)` : ''}${distTxt}`;

  const catBadge = loc.category ? `<span class="badge" style="background:rgba(34,255,85,0.14); border:1px solid var(--pip-green-dim); color:var(--pip-green);">🏷️ ${loc.category}</span>` : '';
  const threatBadge = loc.threat ? `<span class="badge" style="background:rgba(255,170,0,0.14); border:1px solid rgba(255,170,0,0.4); color:var(--pip-amber);">⚠️ Threat: ${loc.threat}</span>` : '';
  const enemyBadge = loc.enemies ? `<span class="badge" style="background:rgba(255,80,80,0.14); border:1px solid rgba(255,80,80,0.35); color:#ff9999;">💀 Enemies: ${loc.enemies}</span>` : '';

  let matchedSettlement = null;
  if (appData?.settlements && appData.settlements.length > 0) {
    const norm = (s) => (s || '').toLowerCase().replace(/[-_']/g, ' ').replace(/\s+/g, ' ').trim();
    const locNorm = norm(loc.name);
    const lx = loc.coords ? loc.coords.x : (loc.x !== undefined ? loc.x : null);
    const ly = loc.coords ? loc.coords.y : (loc.y !== undefined ? loc.y : null);
    matchedSettlement = appData.settlements.find(s => {
      const sn = norm(s.name);
      if (sn && locNorm && (sn === locNorm || locNorm.startsWith(sn + ' ') || sn.startsWith(locNorm + ' '))) return true;
      if (lx !== null && ly !== null && s.x !== undefined && s.y !== undefined) {
        return Math.hypot(lx - s.x, ly - s.y) < 4500;
      }
      return false;
    }) || null;
  }

  const settlementBadge = matchedSettlement
    ? (matchedSettlement.owned
        ? `<span class="badge" style="background:rgba(34,255,85,0.2); border:1px solid #22ff55; color:#a8ffbe;">🏠 Ditt Settlement</span>`
        : `<span class="badge" style="background:rgba(255,184,43,0.18); border:1px solid #ffb82b; color:#ffe08a;">🏠 Möjligt Settlement</span>`)
    : '';

  const hasFloorplan = (appData?.floorplans && (appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || f.name.toLowerCase() === (loc.name || '').toLowerCase()))) ? true : false;
  const fpTargetId = hasFloorplan ? (appData.floorplans[loc.id] ? loc.id : Object.keys(appData.floorplans).find(k => appData.floorplans[k].cell_id === loc.id || appData.floorplans[k].name.toLowerCase() === (loc.name || '').toLowerCase())) : null;
  const enterInteriorBtn = `<button style="padding:4px 10px; font-size:0.75rem; border-color:#00e5ff; color:#b3f7ff; background:rgba(0,229,255,0.18); font-weight:bold; cursor:pointer;" onclick="enterInteriorFromWorld('${fpTargetId || loc.id}')">🏢 Enter Interior Map &amp; Blueprint</button>`;

  regionEl.innerHTML = `
    <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
      ${settlementBadge} ${catBadge} ${threatBadge} ${enemyBadge}
      <button style="padding:4px 9px; font-size:0.75rem; margin-left:4px;" onclick="readPoiLore('${loc.id}')">🔊 Read Field Guide</button>
      ${enterInteriorBtn}
    </div>
  `;

  let loreHtml = '';
  if (loc.lore) {
    loreHtml = `
      <div style="margin-bottom:12px; padding:10px 12px; background:rgba(6,25,12,0.65); border-left:3px solid var(--pip-green); font-size:0.88rem; line-height:1.48; color:#d8ffd9; border-radius:3px;">
        📜 <b>History & Field Notes:</b> ${loc.lore}
      </div>
    `;
  }

  let itemsHtml = '';
  if (loc.items && loc.items.length > 0) {
    itemsHtml = loc.items.map(renderItemCard).join('');
  } else {
    itemsHtml = `<div style="padding:8px; color:#8cd89e; font-size:0.83rem;">ℹ️ No unique perk magazines or bobbleheads cataloged here. Free to scavenge for ammo, scrap, and pre-war loot!</div>`;
  }

  const locksHtml = renderLocksBar(loc.locks);

    const adv = loc.quest_advisor || { status: 'standalone', badge_text: '🟢 SAFE TO CLEAR NOW', badge_color: '#22ff55', quest_name: 'Standalone Location', faction: 'None', advice: 'Standalone Commonwealth location. No blocking main or faction quests. Safe to explore and loot immediately!' };
  const advHtml = `
    <div style="margin-bottom:12px; padding:10px 14px; background:rgba(6,22,12,0.88); border:1.5px solid ${adv.badge_color}; border-radius:6px; box-shadow:0 0 10px ${adv.badge_color}33;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:6px;">
        <span class="badge" style="font-size:0.84rem; font-weight:bold; background:${adv.badge_color}22; border:1px solid ${adv.badge_color}; color:${adv.badge_color}; padding:4px 10px;">
          ${adv.badge_text}
        </span>
        <span style="font-size:0.80rem; color:#c6ffd0;">
          Quest: <b style="color:#ffffff;">${adv.quest_name}</b> ${adv.faction && adv.faction !== 'None' ? `(${adv.faction})` : ''}
        </span>
      </div>
      <div style="font-size:0.86rem; line-height:1.44; color:#ffffff;">
        💡 <b>Clearance Advice:</b> ${adv.advice}
      </div>
    </div>
  `;

  if (loc.is_unmarked) {
    const secHtml = `
      <div style="margin-bottom:12px; padding:12px 14px; background:rgba(0,229,255,0.12); border:1.5px solid #00e5ff; border-radius:6px; box-shadow:0 0 12px rgba(0,229,255,0.25);">
        <div style="font-weight:bold; color:#00e5ff; font-size:0.92rem; margin-bottom:4px;">
          🎁 Unmarked Secret Loot:
        </div>
        <div style="color:#ffffff; font-size:0.90rem; font-weight:bold;">
          ${loc.secret_loot}
        </div>
        <div style="color:#d8f8ff; font-size:0.85rem; line-height:1.48; margin-top:8px;">
          ${loc.description}
        </div>
        <div style="color:#ffe066; font-size:0.83rem; line-height:1.4; margin-top:8px; padding-top:8px; border-top:1px dashed rgba(0,229,255,0.35);">
          💡 <b>Entry & Tactical Tips:</b> ${loc.tips}
        </div>
      </div>
    `;
    container.innerHTML = secHtml;
    return;
  }

  let floorplanBanner = '';
  if (hasFloorplan) {
    floorplanBanner = `
      <div style="margin-bottom:12px; padding:11px 14px; background:rgba(34,255,85,0.12); border:1.5px solid var(--pip-green); border-radius:6px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; box-shadow:0 0 14px rgba(34,255,85,0.22);">
        <div>
          <div style="font-weight:bold; color:var(--pip-green); font-size:0.92rem; display:flex; align-items:center; gap:6px;">
            <span>📐 ARCHITECTURAL BLUEPRINT AVAILABLE</span>
          </div>
          <div style="color:#d8ffd9; font-size:0.80rem; margin-top:2px;">
            Multi-level interior vector schematic with elevation, drainage pumps, and loot pins.
          </div>
        </div>
        <button style="padding:7px 15px; font-size:0.82rem; font-weight:bold; background:var(--pip-green); color:#031004; border:none; border-radius:4px; cursor:pointer; font-family:Consolas, monospace; letter-spacing:0.5px; box-shadow:0 0 10px rgba(34,255,85,0.5);" onclick="openFloorplanModal('${fpTargetId}')">
          📐 VIEW INTERIOR MAP
        </button>
      </div>
    `;
  }

  let settlementBanner = '';
  if (matchedSettlement) {
    const st = matchedSettlement;
    if (st.owned) {
      settlementBanner = `
        <div style="margin-bottom:12px; padding:10px 14px; background:rgba(14,42,20,0.85); border:1.5px solid #22ff55; border-radius:6px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
          <div>
            <div style="font-weight:bold; color:#a8ffbe; font-size:0.92rem;">🏠 DITT SETTLEMENT (UPPLÅST)</div>
            <div style="font-size:0.82rem; color:#d8ffd9; margin-top:2px;">
              👥 ${st.population} invånare &bull; 😊 ${st.happiness}% lycka &bull; 🛏️ ${st.beds} sängar &bull; 🌽 ${Math.round(st.food)} mat &bull; 💧 ${Math.round(st.water)} vatten &bull; 🛡️ ${Math.round(st.safety)} försvar
            </div>
          </div>
          ${st.warnings && st.warnings.length > 0 ? `<span class="badge" style="background:rgba(255,184,43,0.18); border:1px solid #ffb82b; color:#ffe08a;">⚠️ ${st.warnings.join(', ')}</span>` : ''}
        </div>
      `;
    } else {
      settlementBanner = `
        <div style="margin-bottom:12px; padding:10px 14px; background:rgba(42,30,8,0.75); border:1.5px solid #ffb82b; border-radius:6px;">
          <div style="font-weight:bold; color:#ffe08a; font-size:0.92rem;">🏠 MÖJLIGT SETTLEMENT (WORKSHOP FINNS HÄR!)</div>
          <div style="font-size:0.83rem; color:#fff2cc; margin-top:3px; line-height:1.42;">
            Denna plats går att göra till ett eget <b>Settlement</b>! Rensa ut eventuella fiender i området (eller slutför bosättarnas uppdrag) och aktivera sedan den röda <b>Workshopen</b> för att börja bygga.
          </div>
        </div>
      `;
    }
  }

  container.innerHTML = floorplanBanner + settlementBanner + advHtml + loreHtml + itemsHtml + locksHtml;
}

function speakEddieTape(num) {
  if (!appData || !appData.eddie_winter) return;
  const t = appData.eddie_winter.tapes.find(x => x.number === num);
  if (!t) return;
  speakSwedish(`Eddie Winter Holotape ${t.number} at ${t.loc_name}. ${t.where}`, true);
}

function renderEddieWinterSection() {
  if (!appData || !appData.eddie_winter) return;
  const ew = appData.eddie_winter;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  const progressPct = Math.round((ew.collected_count / ew.total_count) * 100);

  const keypadSlots = ew.tapes.map(t => {
    if (t.collected) {
      return `
        <div style="flex:1; min-width:48px; background:rgba(255,184,43,0.18); border:1.5px solid #ffb82b; border-radius:4px; padding:6px 2px; text-align:center;">
          <div style="font-size:0.65rem; color:#ffe8b3;">TAPE ${t.number}</div>
          <div style="font-size:1.05rem; font-weight:bold; color:#ffffff;">✓ CODE</div>
          <div style="font-size:0.62rem; color:#a8ffbe;">DECIPHERED</div>
        </div>
      `;
    } else {
      return `
        <div style="flex:1; min-width:48px; background:rgba(20,20,20,0.5); border:1px dashed #666; border-radius:4px; padding:6px 2px; text-align:center; opacity:0.65;">
          <div style="font-size:0.65rem; color:#888;">TAPE ${t.number}</div>
          <div style="font-size:1.05rem; font-weight:bold; color:#aaa;">🔒 [ ? ]</div>
          <div style="font-size:0.62rem; color:#ff7777;">LOCKED</div>
        </div>
      `;
    }
  }).join('');

  const bunker = ew.bunker;
  const bunkerDistBadge = (bunker && bunker.dist_m !== null && bunker.dist_m !== undefined)
    ? `<span class="dist-pill" style="border-color:${bunker.ready ? '#22ff55' : '#ff9500'}; color:#ffffff;">🧭 ${bunker.dist_m} m ${bunker.direction || ''}</span>`
    : '';

  const bunkerCard = `
    <div style="border:2px solid ${bunker.ready ? '#22ff55' : '#ff9500'}; border-radius:8px; padding:14px; background:rgba(25,18,6,0.85); box-shadow:0 0 14px ${bunker.ready ? 'rgba(34,255,85,0.25)' : 'rgba(255,149,0,0.2)'}; margin-bottom:14px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <div style="font-size:1.15rem; font-weight:bold; color:${bunker.ready ? '#22ff55' : '#ffb82b'};">
            ${bunker.ready ? '🗝️ READY TO BREACH: ' : '🔒 DESTINATION: '} ${bunker.name}
          </div>
          <div style="font-size:0.83rem; color:#ffe8b3; margin-top:3px;">
            📍 Andrew Station (Subway Tunnels Sub-Level) • Target: Mob Boss <b>Eddie Winter</b>
          </div>
        </div>
        <div style="display:flex; gap:8px; align-items:center;">
          ${bunkerDistBadge}
          <button style="padding:6px 12px; font-size:0.82rem; border-color:#ffb82b; color:#ffe8b3; background:rgba(255,184,43,0.18);" onclick="centerOnCoords(${bunker.x}, ${bunker.y}, 3.8)">🗺️ Center Andrew Station</button>
        </div>
      </div>
      <div style="margin-top:10px; padding:9px 12px; background:rgba(0,0,0,0.35); border-left:3px solid ${bunker.ready ? '#22ff55' : '#ff9500'}; border-radius:4px; font-size:0.84rem; line-height:1.45; color:#f0f0f0;">
        <b>Status:</b> ${bunker.ready ? '<span style="color:#22ff55; font-weight:bold;">All 10 holotapes acquired! The keypad cipher code is complete. You can now unlock the bunker blast door in Andrew Station and confront Eddie Winter!</span>' : `<span style="color:#ffb82b;">Bunker keypad locked. Requires all 10 holotapes (${ew.collected_count}/10 gathered, ${10 - ew.collected_count} remaining).</span>`}
        <div style="margin-top:6px; color:#c6ffd0;">
          🎁 <b>Mission Rewards:</b> Unique Weapon <b>Eddie\'s Peace</b> (.44 Revolver with +50% limb damage) &amp; Nick Valentine Companion Perk <b>Close to Metal</b> (+1 terminal guess, 50% faster lockout cooldown).
        </div>
      </div>
    </div>
  `;

  const filteredTapes = ew.tapes.filter(t => {
    if (!q) return true;
    return (t.title + ' ' + t.loc_name + ' ' + t.where).toLowerCase().includes(q);
  });

  const tapesHtml = filteredTapes.map(t => {
    const isCol = t.collected;
    const colClass = isCol ? 'item-card collected' : 'item-card';
    const checkMark = isCol ? '✓' : '';
    const distBadge = (t.dist_m !== null && t.dist_m !== undefined)
      ? `<span class="dist-pill" style="font-size:0.75rem; padding:2px 7px;">🧭 ${t.dist_m} m ${t.direction || ''}</span>`
      : '';

    return `
      <div class="${colClass}" style="border:1.5px solid ${isCol ? 'var(--pip-green-dim)' : '#ffb82b'}; border-radius:6px; padding:12px; background:rgba(18,14,4,0.7); margin-bottom:8px; display:flex; gap:12px; align-items:flex-start; ${isCol ? 'opacity:0.6;' : ''}">
        <div class="check-box" style="margin-top:4px; border-color:${isCol ? 'var(--pip-green)' : '#ffb82b'}; color:${isCol ? 'var(--pip-green)' : '#ffb82b'}; cursor:pointer;" onclick="toggleCollectible('${t.id}')">${checkMark}</div>
        <div style="flex:1;">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
            <div style="font-size:1.0rem; font-weight:bold; color:${isCol ? '#a8ffbe' : '#ffe8b3'};">
              📼 ${t.title} <span style="font-size:0.80rem; font-weight:normal; color:#ffb82b; margin-left:6px;">[Digit Code #${t.number}]</span>
            </div>
            <div style="display:flex; gap:6px; align-items:center;">
              ${distBadge}
              <button style="padding:4px 9px; font-size:0.76rem; border-color:#ffb82b; color:#ffe8b3;" onclick="centerOnCoords(${t.x}, ${t.y}, 4.0)">🗺️ Show on Map</button>
              <button style="padding:4px 9px; font-size:0.76rem;" onclick="speakEddieTape(${t.number})">🔊 Read Aloud</button>
            </div>
          </div>
          <div style="font-size:0.86rem; color:#ffb82b; margin-top:3px; font-weight:bold;">
            📍 Precinct / Station: ${t.loc_name}
          </div>
          <div style="font-size:0.82rem; color:#e0e0e0; margin-top:4px; line-height:1.4; padding:6px 8px; background:rgba(0,0,0,0.3); border-left:2px solid ${isCol ? 'var(--pip-green)' : '#ffb82b'}; border-radius:2px;">
            🔍 <b>Exact Spot:</b> ${t.where}
          </div>
        </div>
      </div>
    `;
  }).join('');

  listEl.innerHTML = `
    <div style="border:2px solid #ffb82b; border-radius:8px; padding:14px; background:rgba(28,20,6,0.9); margin-bottom:14px; box-shadow:0 0 12px rgba(255,184,43,0.2);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <div style="font-size:1.18rem; font-weight:bold; color:#ffb82b; letter-spacing:1px;">
            📁 CASE FILE: OPERATION LONG TIME COMING (NICK VALENTINE)
          </div>
          <div style="font-size:0.83rem; color:#ffe8b3; margin-top:3px;">
            Target: <b>Eddie Winter</b> • Pre-War Boston Mob Kingpin • Status: Hidden in Andrew Station Bunker
          </div>
        </div>
        <div style="font-size:1.0rem; font-weight:bold; color:#ffe8b3; padding:4px 10px; background:rgba(255,184,43,0.18); border:1px solid #ffb82b; border-radius:4px;">
          Tapes: ${ew.collected_count} / ${ew.total_count} (${progressPct}%)
        </div>
      </div>
      <div style="margin-top:10px; font-size:0.84rem; line-height:1.45; color:#f5f0e1;">
        Before the Great War, detective Nick Valentine (the human original) pursued notorious gangster Eddie Winter. Winter struck a deal, became a ghoul intentionally before the bombs fell, and sealed himself inside a subterranean concrete fallout shelter beneath Andrew Station. The Commonwealth police precincts confiscated 10 audio holotapes containing numerical cipher fragments for his bunker blast door keypad. Reconstruct all 10 code fragments to bring Eddie Winter to justice.
      </div>

      <div style="margin-top:12px;">
        <div style="font-size:0.76rem; color:#ffe8b3; margin-bottom:5px; font-weight:bold; letter-spacing:0.5px;">
          🔢 10-DIGIT BUNKER KEYPAD CODE CIPHER:
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          ${keypadSlots}
        </div>
      </div>
    </div>

    ${bunkerCard}

    <div style="font-size:0.92rem; font-weight:bold; color:#ffb82b; margin:12px 0 8px 0; letter-spacing:0.5px;">
      📼 POLICE PRECINCT EVIDENCE LOCKERS &amp; HOLOTAPE REPOSITORIES (10 LOCATIONS)
    </div>
    ${tapesHtml}
  `;
}

function renderCompanionsSection() {
  if (!appData || !appData.companions) return;
  const compData = appData.companions;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  const progressPct = Math.round((compData.unlocked_count / compData.total_count) * 100);
  const items = compData.items
    .filter(c => {
      if (!q) return true;
      return (c.companion + ' ' + c.perk_name + ' ' + c.effect + ' ' + c.likes + ' ' + c.location + ' ' + (c.dlc || '')).toLowerCase().includes(q);
    })
    .slice()
    .sort((a, b) => {
      if (a.unlocked !== b.unlocked) return a.unlocked ? 1 : -1; // ej upplåsta först så man ser nästa mål
      return b.affinity - a.affinity;
    });

  const headerHtml = `
    <div style="border:2px solid #ff79c6; border-radius:8px; padding:14px; background:rgba(36, 12, 28, 0.86); margin-bottom:12px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div style="font-size:1.1rem; font-weight:bold; color:#ff9ed5;">🤝 COMPANION PERKS &amp; AFFINITY TRACKER</div>
        <span class="badge" style="background:rgba(255,121,198,0.2); border:1px solid #ff79c6; color:#ffd6ee; font-size:0.86rem;">
          ${compData.unlocked_count} / ${compData.total_count} Upplåsta (${progressPct}%)
        </span>
      </div>
      <div style="background:#071209; border:1px solid rgba(255,121,198,0.5); border-radius:4px; height:12px; margin:10px 0; overflow:hidden;">
        <div style="background:linear-gradient(90deg, #ff79c6, #22ff55); height:100%; width:${progressPct}%; transition:width 0.3s;"></div>
      </div>
      <div style="font-size:0.82rem; color:#ffe6f4; line-height:1.45;">
        <b>Affinity-steg i Fallout 4:</b> 0–249 <b>Neutral</b> &bull; 250 <b>Liked</b> &bull; 500 <b>Admired</b> &bull; 750 <b>Idolized</b> &bull; 1000 <b>Max (Perk Unlocked!)</b>.<br>
        <span style="color:#a8ffbe;">⚡ Base-game följeslagare läses live direkt från din senaste <code>.fos</code>-sparfil (både Affinity och om Perken redan är upplåst).</span>
        <span style="color:#ffd180;">💡 Obs: Dogmeat &amp; Ada har ingen Affinity-perk (Dogmeat använder istället vanliga <i>Attack Dog</i>-perken).</span>
      </div>
    </div>
  `;

  if (items.length === 0) {
    listEl.innerHTML = headerHtml + '<div style="padding:12px; color:#ffd6ee;">Inga companions matchade din sökning.</div>';
    return;
  }

  const cardsHtml = items.map(c => {
    const isUnlocked = c.unlocked;
    const borderCol = isUnlocked ? '#22ff55' : (c.affinity >= 500 ? '#ffb82b' : 'rgba(255,121,198,0.45)');
    const bgCol = isUnlocked ? 'rgba(14, 34, 18, 0.72)' : 'rgba(18, 12, 20, 0.78)';
    const dlcBadge = c.dlc
      ? `<span class="badge" style="background:rgba(160,120,255,0.18); border:1px solid #a078ff; color:#dfd1ff; font-size:0.72rem;">📦 ${c.dlc}</span>`
      : '';
    const statusBadge = isUnlocked
      ? `<span class="badge" style="background:rgba(34,255,85,0.2); border:1px solid #22ff55; color:#a8ffbe;">✅ PERK UPPLÅST</span>`
      : `<span class="badge" style="background:rgba(255,184,43,0.16); border:1px solid #ffb82b; color:#ffe08a;">📊 ${c.tier} (${Math.round(c.affinity)} / 1000)</span>`;
    const toggleBtn = !c.auto_tracked
      ? `<button style="padding:4px 9px; font-size:0.74rem;" onclick="toggleItem('${c.id}')">${isUnlocked ? '✓ Upplåst (Ångra)' : 'Markera upplåst'}</button>`
      : '';
    const barFill = isUnlocked ? 'linear-gradient(90deg, #22ff55, #69ff94)' : 'linear-gradient(90deg, #ff79c6, #ffb82b)';

    return `
      <div style="border:1px solid ${borderCol}; border-radius:7px; padding:12px; background:${bgCol}; margin-bottom:8px;">
        <div class="loc-header" style="align-items:flex-start;">
          <div>
            <div style="font-size:1.0rem; font-weight:bold; color:#ffffff;">
              👤 ${c.companion} <span style="color:#ff9ed5;">➔ 🏆 ${c.perk_name}</span> ${dlcBadge}
            </div>
            <div style="font-size:0.78rem; color:#9effb5; margin-top:2px;">📍 Hittas: ${c.location}</div>
          </div>
          <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
            ${statusBadge}
            ${toggleBtn}
          </div>
        </div>

        <div style="margin:8px 0; padding:8px 10px; background:rgba(0,0,0,0.32); border-left:3px solid ${borderCol}; border-radius:3px; font-size:0.86rem; color:#eaffef;">
          <b>Effekt:</b> ${c.effect}
        </div>

        <div style="margin:8px 0 6px 0;">
          <div style="display:flex; justify-content:space-between; font-size:0.75rem; color:#ffd6ee; margin-bottom:3px;">
            <span>Affinity Progress</span>
            <span><b>${c.percent}%</b> (${Math.round(c.affinity)} / 1000)</span>
          </div>
          <div style="background:#071209; border:1px solid rgba(255,121,198,0.35); border-radius:4px; height:9px; overflow:hidden;">
            <div style="background:${barFill}; height:100%; width:${c.percent}%; transition:width 0.3s;"></div>
          </div>
        </div>

        <div style="font-size:0.78rem; line-height:1.45; color:#c8ffd4; margin-top:6px;">
          <span style="color:#69ff94;">👍 <b>Gillar:</b></span> ${c.likes}<br>
          <span style="color:#ff8f8f;">👎 <b>Ogillar:</b></span> ${c.dislikes}
          ${c.quest_note ? `<br><span style="color:#ffd180;">⚠️ <b>Krav:</b> ${c.quest_note}</span>` : ''}
        </div>
      </div>
    `;
  }).join('');

  listEl.innerHTML = headerHtml + cardsHtml;
}

function renderLocationsList() {
  if (!appData) return;
  const q = (document.getElementById('searchInput').value || '').trim().toLowerCase();
  const listEl = document.getElementById('locationsList');

  // Special mode: Eddie Winter Case File tab
  if (currentFilter === 'eddie_winter') {
    renderEddieWinterSection();
    return;
  }

  // Special mode: Companion Perks tab
  if (currentFilter === 'companions') {
    renderCompanionsSection();
    return;
  }

  // Special mode: Unmarked Secrets tab
  if (currentFilter === 'unmarked_secrets') {
    const secs = (appData.unmarked_secrets || []).filter(s => {
      if (!q) return true;
      return (s.name + ' ' + s.category + ' ' + s.secret_loot + ' ' + s.description + ' ' + s.tips).toLowerCase().includes(q);
    });
    if (secs.length === 0) {
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No unmarked secrets matched your search.</div>';
      return;
    }
    listEl.innerHTML = secs.map(s => {
      const distBadge = (s.dist_m !== null && s.dist_m !== undefined) ? `<span class="dist-pill">🧭 ${s.dist_m} m ${s.direction || ''}</span>` : '';
      return `
        <div style="border:1.5px solid #00e5ff; border-radius:6px; padding:12px; background:rgba(2,20,26,0.78); box-shadow:0 0 8px rgba(0,229,255,0.15);">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:#70f0ff;">👁️ ${s.name}</div>
              <div class="loc-region" style="color:var(--pip-amber);">⚠️ Threat: ${s.threat}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              <button style="padding:5px 9px; font-size:0.76rem; border-color:#00e5ff; color:#a6f5ff;" onclick="centerOnCoords(${s.x}, ${s.y}, 3.5); selectedMapLocId='${s.id}'; renderActiveDungeon();">🗺️ Show on Map</button>
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="speakSwedish('${s.name.replace("'", "")}. ${s.secret_loot.replace("'", "")}', true)">🔊 Read Aloud</button>
            </div>
          </div>
          <div style="margin-top:8px; padding:8px 10px; background:rgba(0,229,255,0.08); border-left:3px solid #00e5ff; border-radius:3px; font-size:0.83rem; line-height:1.4; color:#ffffff;">
            🎁 <b>Secret Loot:</b> ${s.secret_loot}
            <div style="color:#cceeff; margin-top:4px;">${s.description}</div>
            <div style="color:#ffe066; margin-top:4px; font-size:0.80rem;">💡 <b>Entry / Tips:</b> ${s.tips}</div>
          </div>
        </div>
      `;
    }).join('');
    return;
  }

  // Special mode: Power Armors tab
  if (currentFilter === 'power_armor') {
    const pas = (appData.power_armors || []).filter(pa => {
      if (!q) return true;
      return (pa.name + ' ' + pa.suit_label + ' ' + pa.near_name).toLowerCase().includes(q);
    });
    if (pas.length === 0) {
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No Power Armors matched your search.</div>';
      return;
    }
    listEl.innerHTML = pas.map(pa => {
      const distBadge = (pa.dist_m !== null && pa.dist_m !== undefined)
        ? `<span class="dist-pill">🧭 ${pa.dist_m} m ${pa.direction || ''}</span>`
        : '';
      const statusBadge = pa.claimed
        ? `<span class="status-pill" style="opacity:0.6;">✓ Already claimed / moved</span>`
        : `<span class="status-pill" style="border-color:#c466ff; color:#e5b8ff; background:rgba(196,102,255,0.16); font-weight:bold;">🛡️ IN THE WASTELAND</span>`;
      return `
        <div style="border:1px solid ${pa.claimed ? 'var(--pip-green-dim)' : '#c466ff'}; border-radius:6px; padding:10px; background:rgba(12,18,22,0.7); ${pa.claimed ? 'opacity:0.55;' : ''}">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:${pa.claimed ? 'var(--pip-green)' : '#e5b8ff'};">🛡️ ${pa.name}</div>
              <div class="loc-region" style="color:var(--pip-amber);">⚡ Model: ${pa.suit_label}</div>
              <div style="font-size:0.84rem; color:#b8ffcc; margin-top:3px;">📍 Outdoor spawn in Commonwealth (${pa.near_dist_m} m from <b>${pa.near_name}</b>) • RefID: ${pa.refr_hex}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              ${statusBadge}
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="centerOnCoords(${pa.x}, ${pa.y}, 4.2)">🗺️ Show on Map</button>
            </div>
          </div>
        </div>
      `;
    }).join('');
    return;
  }

  // Special mode: All 314 POIs Field Guide / Lore tab
  if (currentFilter === 'poi_lore') {
    const pois = (appData.all_pois || []).filter(p => {
      if (!q) return true;
      return (p.name + ' ' + (p.category || '') + ' ' + (p.threat || '') + ' ' + (p.enemies || '') + ' ' + (p.lore || '')).toLowerCase().includes(q);
    });
    if (pois.length === 0) {
      listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No locations in the field guide matched your search.</div>';
      return;
    }
    listEl.innerHTML = pois.map(p => {
      const distBadge = (p.dist_m !== null && p.dist_m !== undefined)
        ? `<span class="dist-pill">🧭 ${p.dist_m} m ${p.direction || ''}</span>`
        : '';
      const colBadge = (p.remaining_count > 0)
        ? `<span class="badge badge-magazine" style="font-size:0.75rem;">⭐ ${p.remaining_count} collectible left</span>`
        : (p.has_collectibles ? `<span class="status-pill">✓ Cleared</span>` : `<span class="status-pill" style="opacity:0.6;">⚪ Exploration</span>`);
      return `
        <div style="border:1px solid var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(12,18,22,0.7);">
          <div class="loc-header">
            <div>
              <div class="loc-name" style="color:var(--pip-green);">📍 ${p.name}</div>
              <div style="font-size:0.78rem; color:var(--pip-amber); margin-top:2px;">🏷️ ${p.category} • ⚠️ Threat: ${p.threat} • 💀 ${p.enemies}</div>
            </div>
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
              ${distBadge}
              ${colBadge}
              ${(appData?.floorplans && (appData.floorplans[p.id] || appData.floorplans[`poi_${p.refr_fid}`])) ? `<button style="padding:5px 9px; font-size:0.76rem; border-color:#22ff55; color:#22ff55; background:rgba(34,255,85,0.12);" onclick="openFloorplanModal('${p.id}')">📐 Blueprint</button>` : ''}
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="centerOnCoords(${p.coords.x}, ${p.coords.y}, 3.8); selectedMapLocId='${p.id}'; renderActiveDungeon();">🗺️ Show on Map</button>
              <button style="padding:5px 9px; font-size:0.76rem;" onclick="readPoiLore('${p.id}')">🔊 Read Aloud</button>
            </div>
          </div>
          ${p.quest_advisor ? `
            <div style="margin:6px 0 8px 0; padding:5px 9px; background:${p.quest_advisor.badge_color}18; border-left:3px solid ${p.quest_advisor.badge_color}; border-radius:3px; font-size:0.79rem; line-height:1.35; color:#ffffff;">
              <span style="font-weight:bold; color:${p.quest_advisor.badge_color};">${p.quest_advisor.badge_text}</span>
              <div style="color:#e0e0e0; margin-top:2px;">${p.quest_advisor.advice}</div>
            </div>
          ` : ''}
          <div style="font-size:0.83rem; line-height:1.42; color:#c6ffd0; margin-top:8px; padding-left:8px; border-left:2px solid var(--pip-green-dim);">
            ${p.lore}
          </div>
        </div>
      `;
    }).join('');
    return;
  }

  const filtered = appData.locations.filter(loc => {
    if (q) {
      const lockText = (loc.locks || []).map(l => l.level + ' ' + l.name + ' ' + l.kind).join(' ');
      const hay = (loc.name + ' ' + loc.region + ' ' + loc.aliases.join(' ') + ' ' + lockText + ' ' + loc.items.map(i => i.title + ' ' + i.effect + ' ' + i.where).join(' ')).toLowerCase();
      return hay.includes(q);
    }
    if (currentFilter === 'uncollected') {
      return loc.remaining_count > 0;
    }
    if (currentFilter === 'advisor_safe') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'standalone');
    }
    if (currentFilter === 'advisor_wait') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'wait');
    }
    if (currentFilter === 'advisor_active') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'active');
    }
    if (currentFilter === 'advisor_local') {
      return (loc.quest_advisor && loc.quest_advisor.status === 'local_quest');
    }
    if (currentFilter === 'blueprints') {
      return (appData?.floorplans && (appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || f.name.toLowerCase() === loc.name.toLowerCase())));
    }
    if (currentFilter === 'locks') {
      return loc.locked_count > 0;
    }
    if (currentFilter === 'bobblehead') {
      return loc.items.some(i => i.type === 'bobblehead');
    }
    return true;
  });

  if (filtered.length === 0) {
    listEl.innerHTML = '<div style="padding:12px; color:#9effb5;">No locations matched your filter.</div>';
    return;
  }

  listEl.innerHTML = filtered.map(loc => {
    const distBadge = (loc.dist_m !== null && loc.dist_m !== undefined)
      ? `<span class="dist-pill">🧭 ${loc.dist_m} m ${loc.direction || ''}</span>`
      : '';
    return `
      <div style="border:1px solid var(--pip-green-dim); border-radius:6px; padding:10px; background:rgba(6,20,8,0.65);">
        <div class="loc-header">
          <div>
            <div class="loc-name">📍 ${loc.name}</div>
            <div class="loc-region">${loc.region}</div>
          </div>
          <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
            ${distBadge}
            <span class="status-pill">${loc.remaining_count} left</span>
            ${(appData?.floorplans && (appData.floorplans[loc.id] || Object.values(appData.floorplans).find(f => f.cell_id === loc.id || f.name.toLowerCase() === loc.name.toLowerCase()))) ? `<button style="padding:5px 9px; font-size:0.76rem; border-color:#22ff55; color:#22ff55; background:rgba(34,255,85,0.12); font-weight:bold;" onclick="openFloorplanModal('${appData.floorplans[loc.id] ? loc.id : Object.keys(appData.floorplans).find(k => appData.floorplans[k].cell_id === loc.id || appData.floorplans[k].name.toLowerCase() === loc.name.toLowerCase())}')">📐 Blueprint</button>` : ''}
            <button style="padding:5px 9px; font-size:0.76rem;" onclick="simulateAlert('${loc.id}')">🔊 Read Aloud</button>
          </div>
        </div>
        ${loc.quest_advisor ? `
          <div style="margin:7px 0 9px 0; padding:6px 10px; background:${loc.quest_advisor.badge_color}18; border-left:3px solid ${loc.quest_advisor.badge_color}; border-radius:3px; font-size:0.81rem; line-height:1.35; color:#ffffff;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:4px;">
              <span style="font-weight:bold; color:${loc.quest_advisor.badge_color};">${loc.quest_advisor.badge_text}</span>
              ${loc.quest_advisor.quest_name && loc.quest_advisor.quest_name !== 'None (Standalone)' ? `<span style="font-size:0.77rem; color:#b0ffb8;">${loc.quest_advisor.quest_name}</span>` : ''}
            </div>
            <div style="color:#d5e5d5; margin-top:3px;">${loc.quest_advisor.advice}</div>
          </div>
        ` : ''}
        <div style="margin-top:8px;">
          ${loc.items.map(renderItemCard).join('')}
          ${renderLocksBar(loc.locks)}
        </div>
      </div>
    `;
  }).join('');
}


let currentFactionView = 'all';
let showPeaceSteps = false;

function toggleFactionGuide() {
  const p = document.getElementById('factionGuidePanel');
  if (!p) return;
  const isHidden = (p.style.display === 'none');
  p.style.display = isHidden ? 'block' : 'none';
  const btn = document.getElementById('btnFactionToggle');
  if (btn) btn.className = isHidden ? 'armed' : 'amber';
  if (isHidden) {
    p.scrollIntoView({behavior: 'smooth', block: 'start'});
  }
}

function togglePeaceSteps() {
  showPeaceSteps = !showPeaceSteps;
  const c = document.getElementById('peaceStepsContainer');
  const ic = document.getElementById('peaceToggleIcon');
  if (c) c.style.display = showPeaceSteps ? 'block' : 'none';
  if (ic) ic.innerText = showPeaceSteps ? '[Click to Collapse]' : '[Click to View 8 Golden Steps]';
}

function setFactionView(fKey) {
  currentFactionView = fKey;
  ['btnFacAll', 'btnFacBos', 'btnFacRr', 'btnFacInst', 'btnFacMin'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.className = '';
  });
  const activeMap = {
    'all': 'btnFacAll',
    'brotherhood': 'btnFacBos',
    'railroad': 'btnFacRr',
    'institute': 'btnFacInst',
    'minutemen': 'btnFacMin'
  };
  const activeBtn = document.getElementById(activeMap[fKey]);
  if (activeBtn) activeBtn.className = 'armed';
  renderFactionGuide();
}

function renderFactionGuide() {
  if (!appData || !appData.factions) return;
  const container = document.getElementById('factionColumnsContainer');
  if (!container) return;

  const facKeys = (currentFactionView === 'all')
    ? ['brotherhood', 'railroad', 'institute', 'minutemen']
    : [currentFactionView];

  container.innerHTML = facKeys.map(k => {
    const fac = appData.factions[k];
    if (!fac) return '';

    const questItemsHtml = fac.quests.map(q => {
      let statusBadge = '';
      if (q.status === 'completed') {
        statusBadge = '<span class="badge" style="background:rgba(34,255,85,0.18); border:1px solid #22ff55; color:#22ff55; font-size:0.72rem;">✓ COMPLETED</span>';
      } else if (q.status === 'active') {
        statusBadge = '<span class="badge" style="background:rgba(255,184,43,0.3); border:1px solid #ffb82b; color:#ffb82b; font-size:0.74rem; font-weight:bold; animation:pulseBorder 1.8s infinite;">⚡ ACTIVE (IN QUEST LOG)</span>';
      } else {
        statusBadge = '<span class="badge" style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.22); color:#aaa; font-size:0.72rem;">⚪ Not Started</span>';
      }

      let tierBadge = '';
      if (q.tier === 'safe') {
        tierBadge = '<span class="tier-badge tier-safe">🟢 SAFE ZONE</span>';
      } else if (q.tier === 'caution') {
        tierBadge = '<span class="tier-badge tier-caution">🟡 SWEET SPOT / CAUTION</span>';
      } else if (q.tier === 'danger') {
        tierBadge = '<span class="tier-badge tier-danger">🔴 POINT OF NO RETURN</span>';
      } else if (q.tier === 'endgame') {
        tierBadge = '<span class="tier-badge tier-endgame">🏁 ENDGAME</span>';
      } else {
        tierBadge = '<span class="tier-badge tier-safe">⚪ OPTIONAL</span>';
      }

      const warnHtml = q.cutoff_warning
        ? `<div class="warning-box">⚠️ ${q.cutoff_warning}</div>`
        : '';

      const nodeClass = 'quest-node ' + (q.status === 'active' ? 'active' : (q.status === 'completed' ? 'completed' : ''));

      return `
        <div class="${nodeClass}">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; flex-wrap:wrap;">
            <div style="font-weight:bold; font-size:0.88rem; color:${q.status === 'active' ? 'var(--pip-amber)' : (q.status === 'completed' ? 'var(--pip-green)' : '#ddd')};">
              ${q.name}
            </div>
            <div style="display:flex; gap:5px; align-items:center;">
              ${statusBadge}
              ${tierBadge}
            </div>
          </div>
          <div style="font-size:0.8rem; color:#b0e6bf; margin-top:4px; line-height:1.35;">
            ${q.desc}
          </div>
          ${warnHtml}
        </div>
      `;
    }).join('');

    const rewardsPills = (fac.key_rewards || []).map(r => `
      <span style="display:inline-block; font-size:0.73rem; background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.18); border-radius:3px; padding:2px 6px; margin:2px 2px 0 0; color:#c6ffd0;">
        🎁 ${r}
      </span>
    `).join('');

    return `
      <div style="border:1.5px solid ${fac.color || 'var(--pip-green)'}; border-radius:6px; padding:12px; background:rgba(6,18,10,0.85); display:flex; flex-direction:column;">
        <div style="border-bottom:1px solid ${fac.color || 'var(--pip-green)'}; padding-bottom:8px; margin-bottom:10px;">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span style="font-size:1.1rem; font-weight:bold; color:${fac.color};">${fac.icon} ${fac.name}</span>
            <span class="status-pill" style="border-color:${fac.color}; color:${fac.color}; font-size:0.75rem;">${fac.completed_count} / ${fac.total_count} Done</span>
          </div>
          <div style="font-size:0.8rem; color:#9effb5; margin-top:4px;">
            ${fac.summary}
          </div>
          <div style="margin-top:8px; background:rgba(255,184,43,0.14); border:1px solid var(--pip-amber); padding:5px 8px; border-radius:4px; font-size:0.78rem; color:#ffe599;">
            🛑 <b>Max Safe Point:</b> ${fac.max_safe_quest}
          </div>
          <div style="margin-top:8px;">
            ${rewardsPills}
          </div>
        </div>
        <div style="flex:1; overflow-y:auto; max-height:560px; padding-right:4px;">
          ${questItemsHtml}
        </div>
      </div>
    `;
  }).join('');
}

let clientObservedServerStartTime = null;

async function fetchStatus() {
  try {
    const res = await fetch('/api/status');
    const data = await res.json();

    if (data.server_start_time) {
      if (clientObservedServerStartTime === null) {
        clientObservedServerStartTime = data.server_start_time;
      } else if (clientObservedServerStartTime !== data.server_start_time) {
        console.log("Server update/restart detected! Auto-reloading page...");
        location.reload();
        return;
      }
    }

    appData = data;

    const liveLocalPos = getLocalPlayerPosition();
    if (liveLocalPos && typeof liveLocalPos.floor === 'number') {
      automapPlayerFloor = liveLocalPos.floor;
    }
    updateFloorControlsUI();

    if (data.latest_save) {
      const s = data.latest_save;
      document.getElementById('charStatus').innerText =
        `Character: ${s.player_name} (Level ${s.level}) • Current Zone: ${s.location_name}`;
      document.getElementById('saveStatus').innerText =
        `Last save: ${s.time_str.split(' ')[1]}`;
    } else {
      const charEl = document.getElementById('charStatus');
      const saveEl = document.getElementById('saveStatus');
      if (charEl) charEl.innerText = `Console / Network Mode • ${data.companion?.connected ? 'Online' : 'Awaiting Connection'}`;
      if (saveEl) saveEl.innerText = data.player_coords ? `GPS: X:${Math.round(data.player_coords.x)}, Y:${Math.round(data.player_coords.y)}` : 'Pip-Boy Companion Streaming Active';
    }

    document.getElementById('totalProgress').innerText =
      `Collected (${data.stats.character}): ${data.stats.total_collected} / ${data.stats.total_items}`;

    if (data.eddie_winter) {
      const ewEl = document.getElementById('eddieTabCount');
      if (ewEl) ewEl.innerText = `${data.eddie_winter.collected_count}/${data.eddie_winter.total_count}`;
    }
    if (data.companions) {
      const compEl = document.getElementById('compTabCount');
      if (compEl) compEl.innerText = `${data.companions.unlocked_count}/${data.companions.total_count}`;
    }

    if (!hasCenteredInitially && data.player_coords && data.player_coords.x !== null) {
      hasCenteredInitially = true;
      centerOnPlayer(2.8);
    }

    if (lastSeenEventId === null) {
      document.getElementById('chkNtfy').checked = !!data.settings.ntfy_enabled;
      document.getElementById('txtNtfyTopic').value = data.settings.ntfy_topic || '';
      document.getElementById('chkPcBeep').checked = !!data.settings.pc_beep_enabled;
      if (document.getElementById('txtTargetHost') && data.settings.target_host) {
        document.getElementById('txtTargetHost').value = data.settings.target_host;
      }
      lastSeenEventId = data.event_counter;
    } else if (data.event_counter > lastSeenEventId && data.last_alert) {
      lastSeenEventId = data.event_counter;
      selectedMapLocId = null;
      const alertObj = data.last_alert;
      if (voiceAlertsEnabled || chimeOnlyEnabled) {
        playPipBoyChime();
      }
      if (voiceAlertsEnabled && !chimeOnlyEnabled) {
        speakSwedish(alertObj.speech_text, false);
      }
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(`☢️ ${alertObj.location_name}`, { body: alertObj.speech_text });
      }
    }

    const comp = data.companion || null;
    if (comp) {
      const dot = document.getElementById('companionDot');
      const txt = document.getElementById('companionText');
      const pill = document.getElementById('connStatusPill');
      if (pill) {
        if (comp.connected) {
          pill.innerText = `Connected: ${comp.host}:${comp.port}`;
          pill.style.color = 'var(--pip-green)';
          pill.style.borderColor = 'var(--pip-green)';
          pill.style.background = 'rgba(34,255,85,0.18)';
        } else {
          pill.innerText = `Disconnected (Probing ${comp.host}:${comp.port})`;
          pill.style.color = '#ffaa00';
          pill.style.borderColor = '#ffaa00';
          pill.style.background = 'rgba(255,170,0,0.12)';
        }
      }
      if (dot && txt) {
        if (comp.connected) {
          dot.className = 'companion-dot online';
          txt.innerHTML = `<b style="color:#22ff55;">LIVE PIP-BOY PROTOCOL ONLINE</b> • ${comp.host}:${comp.port} (${comp.has_local_map ? 'Local Map Streaming' : 'Connected'})`;
        } else {
          dot.className = 'companion-dot';
          txt.innerText = `Pip-Boy Protocol: Probing ${comp.host || '127.0.0.1'}:${comp.port || 27000}...`;
        }
      }

      // CRITICAL: When live cell switches, reset automap tiles and re-fit camera!
      if (lastLiveAutomapCellId !== comp.active_cell_id) {
        lastLiveAutomapCellId = comp.active_cell_id;
        if (viewedAutomapCellId === 'auto') {
          automapTiles.clear();
          automapInitialFitted = false;
        }
      }

      const isViewingLive = (viewedAutomapCellId === 'auto' || viewedAutomapCellId === comp.active_cell_id);

      if (comp.tiles_manifest && comp.tiles_manifest.length > 0) {
        if (isViewingLive) {
          for (const m of comp.tiles_manifest) {
            if (!automapTiles.has(m.id)) {
              const img = new Image();
              img.onload = () => {
                if (currentMapMode === 'local' && (viewedAutomapCellId === 'auto' || viewedAutomapCellId === comp.active_cell_id)) {
                  if (!automapInitialFitted || (automapCenterWx === 0 && automapCenterWy === 0)) {
                    fitAllAutomapTiles();
                  } else {
                    drawAutomapCanvas();
                  }
                }
              };
              img.src = '/api/local_map/tile/' + encodeURIComponent(comp.active_cell_id || 'Commonwealth') + '/' + m.id;
              const b = (m.nw && m.ne && m.sw) ? computeTileBounds(m.nw, m.ne, m.sw) : null;
              automapTiles.set(m.id, { ...m, ...(b || {}), img });
            }
          }
        }
        if (comp.active_cell_id === 'Commonwealth') {
          for (const m of comp.tiles_manifest) {
            if (!outdoorMapTiles.has(m.id)) {
              const img = new Image();
              img.onload = () => { if (currentMapMode === 'world') drawPipboyMap(); };
              img.src = '/api/local_map/tile/Commonwealth/' + m.id;
              const b = (m.nw && m.ne && m.sw) ? computeTileBounds(m.nw, m.ne, m.sw) : null;
              outdoorMapTiles.set(m.id, { ...m, ...(b || {}), img });
            }
          }
        }
      } else if (comp.local_map && comp.local_map.png_base64 && isViewingLive) {
        const lm = comp.local_map;
        const tid = 'initial_tile';
        if (!automapTiles.has(tid)) {
          const img = new Image();
          img.onload = () => {
            if (currentMapMode === 'local' && (viewedAutomapCellId === 'auto' || viewedAutomapCellId === comp.active_cell_id)) {
              drawAutomapCanvas();
            }
            if (!automapInitialFitted && automapTiles.size > 0) {
              fitAllAutomapTiles();
            }
          };
          img.src = lm.png_base64;
          const b = computeTileBounds(lm.nw, lm.ne, lm.sw) || { min_x: 0, max_x: 0, min_y: 0, max_y: 0, span_x: 0, span_y: 0 };
          automapTiles.set(tid, {
            id: tid,
            width: lm.width,
            height: lm.height,
            nw: lm.nw,
            ne: lm.ne,
            sw: lm.sw,
            ...b,
            img
          });
        }
      }

      if (comp.all_facilities && comp.all_facilities.length > 0) {
        const sel = document.getElementById('automapFacilitySelect');
        if (sel) {
          sel.style.display = 'inline-block';
          const currentChosen = (viewedAutomapCellId === 'auto') ? 'auto' : viewedAutomapCellId;
          const liveName = comp.active_cell_name || comp.active_cell_id || 'Live';
          const signature = currentChosen + '|' + comp.active_cell_id + '|' + comp.all_facilities.map(f => f.cell_id + ':' + f.tile_count).join(',');
          if (sel.dataset.lastSig !== signature) {
            sel.dataset.lastSig = signature;
            let opts = `<option value="auto" ${currentChosen === 'auto' ? 'selected' : ''}>🟢 Live Stream (${liveName})</option>`;
            opts += comp.all_facilities.map(f => {
              const isLive = (f.cell_id === comp.active_cell_id);
              const isSel = (currentChosen === f.cell_id);
              return `<option value="${f.cell_id}" ${isSel ? 'selected' : ''}>🏢 ${f.location_name || f.cell_id} (${f.tile_count} ${f.tile_count === 1 ? 'sektion' : 'sektioner'})${isLive ? ' • Nuvarande' : ''}</option>`;
            }).join('');
            sel.innerHTML = opts;
          }
        }
      }
    }

    if (autoDoorSwitch && !userManuallySelectedLocal) {
      let isInterior = false;
      if (comp && comp.connected && comp.active_cell_id && comp.active_cell_id !== 'Commonwealth') {
        isInterior = true;
      } else if (data.latest_save) {
        isInterior = !data.latest_save.is_exterior;
      }
      if (isInterior && currentMapMode === 'world') {
        setMapMode('local');
      } else if (!isInterior && currentMapMode === 'local') {
        setMapMode('world');
      }
    }

    renderActiveDungeon();
    renderSettlementsList();
    renderFactionGuide();
    renderLocationsList();
    if (currentMapMode === 'world') {
      drawPipboyMap();
    } else {
      renderLocalInteriorMap();
      drawAutomapCanvas();
    }
  } catch (e) {
    console.error("fetchStatus error:", e);
  }
}

function openFloorplanModal(locId) {
  if (!appData?.floorplans) return;
  const fp = appData.floorplans[locId] || Object.values(appData.floorplans).find(f => f.cell_id === locId || f.name.toLowerCase() === (locId || '').toLowerCase());
  if (!fp) {
    alert("Architectural floorplan not yet mapped for this location.");
    return;
  }
  document.getElementById('fpModalTitle').innerText = `📐 ${fp.name.toUpperCase()}`;
  document.getElementById('fpModalSubtitle').innerText = `${fp.quest ? `Quest: ${fp.quest} • ` : ''}Interior Cell: ${fp.cell_id}`;

  let levelSvg = '';
  if (fp.levels && fp.levels.length > 0) {
    const lvl = fp.levels[0];
    levelSvg = `
      <div class="floorplan-svg-wrap">
        <svg viewBox="${lvl.svg_viewbox}" xmlns="http://www.w3.org/2000/svg">
          ${lvl.svg_content}
        </svg>
      </div>
    `;
  }

  let stepsHtml = '';
  if (fp.walkthrough_steps && fp.walkthrough_steps.length > 0) {
    stepsHtml = `
      <div style="margin-top:14px;">
        <div style="font-weight:bold; color:var(--pip-amber); font-size:0.95rem; margin-bottom:10px; display:flex; align-items:center; gap:6px;">
          <span>🚶 STEP-BY-STEP CLEARANCE WALKTHROUGH</span>
        </div>
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:10px;">
          ${fp.walkthrough_steps.map(s => `
            <div style="background:rgba(6,24,12,0.85); border:1px solid var(--pip-green-dim); border-left:3.5px solid #22ff55; border-radius:5px; padding:10px 12px;">
              <div style="font-weight:bold; color:#22ff55; font-size:0.86rem; margin-bottom:4px;">
                ${s.step}. ${s.title}
              </div>
              <div style="color:#d8ffd9; font-size:0.82rem; line-height:1.45;">
                ${s.desc}
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  document.getElementById('fpModalBody').innerHTML = `
    <div style="margin-bottom:12px; padding:10px 14px; background:rgba(34,255,85,0.06); border-left:3px solid var(--pip-green); font-size:0.86rem; line-height:1.45; color:#c6ffd0;">
      📜 <b>Facility Overview:</b> ${fp.summary}
    </div>
    ${levelSvg}
    ${stepsHtml}
  `;

  document.getElementById('floorplanModal').style.display = 'flex';
}

function closeFloorplanModal() {
  const modal = document.getElementById('floorplanModal');
  if (modal) modal.style.display = 'none';
}

function onFloorplanBackdropClick(e) {
  if (e.target && e.target.id === 'floorplanModal') {
    closeFloorplanModal();
  }
}

document.addEventListener('keydown', function(e) {
  if (e.key === 'Escape') {
    closeFloorplanModal();
  }
});

function saveCollapsedState() {
  try {
    const state = {};
    document.querySelectorAll('.container > .panel').forEach((panel, idx) => {
      const key = panel.id || `panel_${idx}`;
      state[key] = panel.classList.contains('collapsed');
    });
    localStorage.setItem('pipboy_collapsed_panels', JSON.stringify(state));
  } catch (e) {}
}

function updateCollapseAllButton() {
  const btn = document.getElementById('btnCollapseAll');
  if (!btn) return;
  const visiblePanels = Array.from(document.querySelectorAll('.container > .panel'))
    .filter(p => window.getComputedStyle(p).display !== 'none');
  const allCollapsed = visiblePanels.length > 0 && visiblePanels.every(p => p.classList.contains('collapsed'));
  btn.innerHTML = allCollapsed ? '📁 Expand All' : '📂 Collapse All';
}

function toggleAllPanels() {
  const visiblePanels = Array.from(document.querySelectorAll('.container > .panel'))
    .filter(p => window.getComputedStyle(p).display !== 'none');
  const shouldCollapse = !visiblePanels.every(p => p.classList.contains('collapsed'));
  document.querySelectorAll('.container > .panel').forEach(panel => {
    if (shouldCollapse) {
      panel.classList.add('collapsed');
    } else {
      panel.classList.remove('collapsed');
    }
  });
  saveCollapsedState();
  updateCollapseAllButton();
  if (!shouldCollapse && typeof drawPipboyMap === 'function') {
    setTimeout(() => {
      if (currentMapMode === 'world') drawPipboyMap();
      else if (typeof drawAutomapCanvas === 'function') drawAutomapCanvas();
    }, 20);
  }
}

function initCollapsiblePanels() {
  let saved = {};
  try {
    saved = JSON.parse(localStorage.getItem('pipboy_collapsed_panels') || '{}') || {};
  } catch (e) {}

  document.querySelectorAll('.container > .panel').forEach((panel, idx) => {
    const key = panel.id || `panel_${idx}`;
    const title = panel.querySelector('.panel-title');
    if (!title) return;

    if (!title.querySelector('.panel-chevron')) {
      const chev = document.createElement('span');
      chev.className = 'panel-chevron';
      chev.innerText = '▼';
      const firstChild = title.firstElementChild;
      if (firstChild && firstChild.tagName === 'SPAN') {
        firstChild.prepend(chev);
      } else {
        title.prepend(chev);
      }
    }

    if (saved[key] === true) {
      panel.classList.add('collapsed');
    }

    title.title = 'Klicka för att fälla ihop / visa sektionen';
    title.addEventListener('click', (e) => {
      if (e.target.closest('button, input, label, select, a')) return;
      panel.classList.toggle('collapsed');
      saveCollapsedState();
      updateCollapseAllButton();
      if (!panel.classList.contains('collapsed') && panel.querySelector('#pipboyMapCanvas, #localAutomapCanvas')) {
        setTimeout(() => {
          if (currentMapMode === 'world' && typeof drawPipboyMap === 'function') drawPipboyMap();
          else if (typeof drawAutomapCanvas === 'function') drawAutomapCanvas();
        }, 20);
      }
    });
  });

  updateCollapseAllButton();
}

initCollapsiblePanels();

setInterval(fetchStatus, 1200);
fetchStatus();
