"""Generate and compile SmartScrapperScript.psc for Fallout 4 (Base + all DLCs) with real material tally."""
import pathlib
import struct
import subprocess
import zlib

FO4_DIR = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4")
DATA_DIR = FO4_DIR / "Data"
OUT_PSC = DATA_DIR / "Scripts" / "Source" / "User" / "SmartScrapperScript.psc"
OUT_PEX_DIR = DATA_DIR / "Scripts"
COMPILER = FO4_DIR / "Papyrus Compiler" / "PapyrusCompiler.exe"
FLAGS_FILE = DATA_DIR / "Scripts" / "Source" / "Base" / "Institute_Papyrus_Flags.flg"
IMPORT_DIRS = f"{DATA_DIR / 'Scripts' / 'Source' / 'User'};{DATA_DIR / 'Scripts' / 'Source' / 'Base'}"

ESMS = [
    "Fallout4.esm",
    "DLCRobot.esm",
    "DLCCoast.esm",
    "DLCworkshop03.esm",
    "DLCNukaWorld.esm",
]

SKIP_SIGS = {b"DOOR", b"ACTI", b"LIGH"}


def clean_mat_name(edid: str) -> str:
    s = edid
    if s.startswith("c_"):
        s = s[2:]
    if s.endswith("_scrap"):
        s = s[:-6]
    # Add space before inner capitals: NuclearMaterial -> Nuclear Material
    out = []
    for idx, ch in enumerate(s):
        if idx > 0 and ch.isupper() and s[idx - 1].islower():
            out.append(" ")
        out.append(ch)
    return "".join(out) or edid


def parse_esm(path: pathlib.Path):
    data = path.read_bytes()
    flsts: dict[int, list[int]] = {}
    cobjs: list[tuple[int, str, int, list[tuple[int, int]]]] = []
    sigs: dict[int, bytes] = {}
    cmpos: dict[int, int] = {}
    misc_edids: dict[int, str] = {}

    def walk(start: int, end: int):
        p = start
        while p + 24 <= end:
            sig = data[p : p + 4]
            sz = struct.unpack_from("<I", data, p + 4)[0]
            if sig == b"GRUP":
                walk(p + 24, p + sz)
                p += sz
            else:
                flags = struct.unpack_from("<I", data, p + 8)[0]
                fid = struct.unpack_from("<I", data, p + 12)[0]
                sigs[fid] = sig
                if sig in (b"FLST", b"COBJ", b"CMPO", b"MISC"):
                    rec = data[p + 24 : p + 24 + sz]
                    if flags & 0x00040000:
                        try:
                            rec = zlib.decompress(rec[4:])
                        except Exception:
                            rec = b""
                    edid, cnam, fnam, mnam, lnams, comps = "", None, None, 0, [], []
                    rp = 0
                    while rp + 6 <= len(rec):
                        ssig = rec[rp : rp + 4]
                        ssz = struct.unpack_from("<H", rec, rp + 4)[0]
                        sub = rec[rp + 6 : rp + 6 + ssz]
                        rp += 6 + ssz
                        if ssig == b"EDID":
                            edid = sub.rstrip(b"\x00").decode("latin1", "replace")
                        elif ssig == b"CNAM" and len(sub) == 4:
                            cnam = struct.unpack_from("<I", sub, 0)[0]
                        elif ssig == b"FNAM" and len(sub) == 4:
                            fnam = struct.unpack_from("<I", sub, 0)[0]
                        elif ssig == b"MNAM" and len(sub) == 4:
                            mnam = struct.unpack_from("<I", sub, 0)[0]
                        elif ssig == b"LNAM" and len(sub) == 4:
                            lnams.append(struct.unpack_from("<I", sub, 0)[0])
                        elif ssig == b"FVPA" and len(sub) >= 8:
                            for i in range(0, len(sub), 8):
                                comps.append(struct.unpack_from("<II", sub, i))
                    if sig == b"FLST":
                        flsts[fid] = lnams
                    elif sig == b"CMPO":
                        cmpos[fid & 0x00FFFFFF] = mnam & 0x00FFFFFF
                    elif sig == b"MISC":
                        misc_edids[fid & 0x00FFFFFF] = edid
                    elif sig == b"COBJ" and (
                        fnam == 0x00106D8F
                        or (edid and "workshop_co_scrap" in edid.lower())
                    ):
                        cobjs.append((fid, edid, cnam or 0, comps))
                p += 24 + sz

    walk(0, len(data))
    return flsts, cobjs, sigs, cmpos, misc_edids


def main():
    fo4_flsts, fo4_cobjs, fo4_sigs, fo4_cmpos, fo4_misc_edids = parse_esm(
        DATA_DIR / "Fallout4.esm"
    )

    def resolve_scrap_misc(raw_fid: int) -> int:
        low = raw_fid & 0x00FFFFFF
        if low in fo4_cmpos and fo4_cmpos[low]:
            return fo4_cmpos[low]
        return low

    # Collect safe vanilla CONT + FURN + Junk MISC for DeepClean
    bad_words = (
        "workbench", "workshop", "crafting", "powerarmor", "vendor",
        "marker", "dummy", "test", "template", "invisible", "debug", "quest",
    )
    junk_skip_words = (
        "bobblehead", "quest", "key", "card", "board", "token", "holotape",
        "note", "caps", "dummy", "test", "marker", "unscrappable",
    )
    deep_entries: list[tuple[str, int]] = []
    deep_seen: set[tuple[str, int]] = set()
    for esm_name in ("Fallout4.esm", "DLCworkshop03.esm"):
        d_bytes = (DATA_DIR / esm_name).read_bytes()

        def _walk_deep(s: int, e: int):
            p = s
            while p + 24 <= e:
                sig = d_bytes[p : p + 4]
                sz = struct.unpack_from("<I", d_bytes, p + 4)[0]
                if sig == b"GRUP":
                    _walk_deep(p + 24, p + sz)
                    p += sz
                else:
                    if sig in (b"CONT", b"FURN", b"MISC"):
                        flags = struct.unpack_from("<I", d_bytes, p + 8)[0]
                        fid = struct.unpack_from("<I", d_bytes, p + 12)[0]
                        rec = d_bytes[p + 24 : p + 24 + sz]
                        if flags & 0x00040000:
                            try:
                                rec = zlib.decompress(rec[4:])
                            except Exception:
                                rec = b""
                        edid = ""
                        has_cvpa = False
                        rp = 0
                        while rp + 6 <= len(rec):
                            ssig = rec[rp : rp + 4]
                            ssz = struct.unpack_from("<H", rec, rp + 4)[0]
                            if ssig == b"EDID":
                                edid = rec[rp + 6 : rp + 6 + ssz].rstrip(b"\x00").decode("latin1", "replace")
                            elif ssig == b"CVPA":
                                has_cvpa = True
                            rp += 6 + ssz
                        el = edid.lower()
                        keep = False
                        if sig in (b"CONT", b"FURN"):
                            keep = bool(edid and not any(w in el for w in bad_words))
                        elif sig == b"MISC":
                            keep = bool(has_cvpa and edid and not any(w in el for w in junk_skip_words))
                        if keep:
                            t_esm = "Fallout4.esm" if (fid >> 24) == 0 else esm_name
                            low24 = fid & 0x00FFFFFF
                            if (t_esm, low24) not in deep_seen:
                                deep_seen.add((t_esm, low24))
                                deep_entries.append((t_esm, low24))
                    p += 24 + sz

        _walk_deep(0, len(d_bytes))
    print(f"Collected {len(deep_entries)} safe vanilla CONT/FURN/MISC-Junk base forms for DeepClean.")

    # Collect scrap entries with resolved primary & secondary MISC materials
    entries: list[tuple[str, int, int, int, int, int]] = []
    seen: set[tuple[str, int]] = set()
    used_mats: dict[int, int] = {}  # misc_fid -> index

    def get_mat_idx(mfid: int) -> int:
        if mfid not in used_mats:
            used_mats[mfid] = len(used_mats)
        return used_mats[mfid]

    for esm_name in ESMS:
        if esm_name == "Fallout4.esm":
            flsts, cobjs, sigs = fo4_flsts, fo4_cobjs, fo4_sigs
        else:
            flsts, cobjs, sigs, _, _ = parse_esm(DATA_DIR / esm_name)

        for _fid, _edid, cnam, comps in cobjs:
            if not cnam or not comps:
                continue
            resolved: list[tuple[int, int]] = []
            for raw_mf, raw_cnt in comps:
                mf = resolve_scrap_misc(raw_mf)
                if mf in fo4_misc_edids:
                    resolved.append((mf, max(1, min(99, int(raw_cnt)))))
            if not resolved:
                resolved = [(0x000731A4, 2)]  # fallback Steel

            m1_fid, c1 = resolved[0]
            m1_idx = get_mat_idx(m1_fid)
            if len(resolved) > 1:
                m2_fid, c2 = resolved[1]
                m2_idx = get_mat_idx(m2_fid)
            else:
                m2_idx, c2 = 0, 0

            items = flsts.get(cnam, [cnam])
            for it in items:
                s = sigs.get(it) or fo4_sigs.get(it)
                if s in SKIP_SIGS:
                    continue
                target_esm = "Fallout4.esm" if (it >> 24) == 0 else esm_name
                low24 = it & 0x00FFFFFF
                key = (target_esm, low24)
                if key in seen:
                    continue
                seen.add(key)
                entries.append((target_esm, low24, m1_idx, c1, m2_idx, c2))

    mat_list: list[tuple[int, str]] = [None] * len(used_mats)  # type: ignore
    for mfid, midx in used_mats.items():
        mat_list[midx] = (mfid, clean_mat_name(fo4_misc_edids.get(mfid, hex(mfid))))

    print(f"Collected {len(entries)} unique safe scrapable base forms across {len(mat_list)} real materials.")

    lines = [
        "Scriptname SmartScrapperScript extends Quest",
        "",
        "FormList Property SmartScrapList Auto",
        "Holotape Property SmartScrapperHolotape Auto",
        "Int Property ScriptVersion = 0 Auto Hidden",
        "",
        "Event OnInit()",
        "    EnsureHolotape()",
        '    RegisterForRemoteEvent(Game.GetPlayer(), "OnPlayerLoadGame")',
        "EndEvent",
        "",
        "Event Actor.OnPlayerLoadGame(Actor akSender)",
        "    EnsureHolotape()",
        "EndEvent",
        "",
        "Function EnsureHolotape()",
        "    Actor p = Game.GetPlayer()",
        "    Holotape ht = SmartScrapperHolotape",
        "    if !ht",
        '        ht = Game.GetFormFromFile(0x00000F9A, "SmartScrapper.esp") as Holotape',
        "    endif",
        "    if p && ht && p.GetItemCount(ht) == 0",
        "        p.AddItem(ht, 1, true)",
        "    endif",
        "EndFunction",
        "",
        "ObjectReference Function FindActiveWorkshop()",
        "    Actor p = Game.GetPlayer()",
        '    Keyword wsKW = Game.GetFormFromFile(0x00054BA7, "Fallout4.esm") as Keyword',
        "    if !wsKW",
        "        return None",
        "    endif",
        "    ObjectReference[] candidates = p.FindAllReferencesWithKeyword(wsKW, 15000.0)",
        "    Int i = 0",
        "    while i < candidates.Length",
        "        ObjectReference c = candidates[i]",
        "        if c && p.IsWithinBuildableArea(c)",
        "            return c",
        "        endif",
        "        i += 1",
        "    endwhile",
        "    return None",
        "EndFunction",
        "",
        "Function AddEntry(String esmName, Int baseFid)",
        "    Form f = Game.GetFormFromFile(baseFid, esmName)",
        "    if f",
        "        SmartScrapList.AddForm(f)",
        "    endif",
        "EndFunction",
        "",
    ]

    chunk_size = 80
    num_chunks = (len(entries) + chunk_size - 1) // chunk_size
    for c_idx in range(num_chunks):
        chunk = entries[c_idx * chunk_size : (c_idx + 1) * chunk_size]
        lines.append(f"Function InitChunk{c_idx}()")
        for esm_name, low24, _, _, _, _ in chunk:
            lines.append(f'    AddEntry("{esm_name}", {low24})')
        lines.append("EndFunction")
        lines.append("")

    lines.append("Function InitScrapList()")
    lines.append("    if !SmartScrapList")
    lines.append("        return")
    lines.append("    endif")
    lines.append("    SmartScrapList.Revert()")
    for c_idx in range(num_chunks):
        if c_idx > 0 and c_idx % 4 == 0:
            pct = int((c_idx * 100) / num_chunks)
            lines.append(f'    Debug.Notification("Smart Scrapper: Indexing database ({pct}%)...")')
        lines.append(f"    InitChunk{c_idx}()")
    lines.append("EndFunction")
    lines.append("")

    # Fast binary-partitioned lookup by low24 -> packed (m1_idx*100 + c1) and (m2_idx*100 + c2)
    # Deduplicate by low24 and sort ascending
    by_low24: dict[int, tuple[int, int]] = {}
    for _, low24, m1_idx, c1, m2_idx, c2 in entries:
        code1 = m1_idx * 100 + c1
        code2 = (m2_idx * 100 + c2) if c2 > 0 else 0
        by_low24[low24] = (code1, code2)

    sorted_low = sorted(by_low24.items())
    lookup_chunk_size = 100
    l_chunks = [sorted_low[i : i + lookup_chunk_size] for i in range(0, len(sorted_low), lookup_chunk_size)]

    for idx_c, lchunk in enumerate(l_chunks):
        lines.append(f"Int Function LookupCode1_{idx_c}(Int low24)")
        for j, (l24, (code1, _)) in enumerate(lchunk):
            kw = "if" if j == 0 else "elseif"
            lines.append(f"    {kw} low24 == {l24}")
            lines.append(f"        return {code1}")
        lines.append("    endif")
        lines.append("    return -1")
        lines.append("EndFunction")
        lines.append("")

        lines.append(f"Int Function LookupCode2_{idx_c}(Int low24)")
        has_any = False
        for l24, (_, code2) in lchunk:
            if code2 > 0:
                kw = "if" if not has_any else "elseif"
                has_any = True
                lines.append(f"    {kw} low24 == {l24}")
                lines.append(f"        return {code2}")
        if has_any:
            lines.append("    endif")
        lines.append("    return 0")
        lines.append("EndFunction")
        lines.append("")

    lines.append("Int Function GetMatCode1(Int low24)")
    for idx_c, lchunk in enumerate(l_chunks):
        kw = "if" if idx_c == 0 else "elseif"
        hi = lchunk[-1][0]
        if idx_c < len(l_chunks) - 1:
            lines.append(f"    {kw} low24 <= {hi}")
        else:
            lines.append("    else")
        lines.append(f"        return LookupCode1_{idx_c}(low24)")
    lines.append("    endif")
    lines.append("EndFunction")
    lines.append("")

    lines.append("Int Function GetMatCode2(Int low24)")
    for idx_c, lchunk in enumerate(l_chunks):
        kw = "if" if idx_c == 0 else "elseif"
        hi = lchunk[-1][0]
        if idx_c < len(l_chunks) - 1:
            lines.append(f"    {kw} low24 <= {hi}")
        else:
            lines.append("    else")
        lines.append(f"        return LookupCode2_{idx_c}(low24)")
    lines.append("    endif")
    lines.append("EndFunction")
    lines.append("")

    num_mats = len(mat_list)
    lines += [
        "Function RunScrap(Bool bDryRun)",
        '    Debug.Notification("Smart Scrapper: Scanning settlement...")',
        "    ObjectReference ws = FindActiveWorkshop()",
        "    if !ws",
        '        Debug.MessageBox("Smart Scrapper: You must be standing inside a settlement build area!")',
        "        return",
        "    endif",
        "    if !SmartScrapList",
        '        Debug.MessageBox("Smart Scrapper Error: SmartScrapList property is not assigned!")',
        "        return",
        "    endif",
        "    if SmartScrapList.GetSize() == 0 || ScriptVersion < 3",
        "        ScriptVersion = 3",
        '        Debug.Notification("Smart Scrapper v3: Indexing real material table...")',
        "        InitScrapList()",
        "    endif",
        "",
        f"    Int[] matTotals = new Int[{num_mats}]",
        '    Keyword unscrappableKW = Game.GetFormFromFile(0x001CC46A, "Fallout4.esm") as Keyword',
        "    Actor p = Game.GetPlayer()",
        "    ObjectReference[] refs = p.FindAllReferencesOfType(SmartScrapList, 12000.0)",
        "    Int scrapCount = 0",
        "    Int protectedCount = 0",
        "    Int i = 0",
        "    while i < refs.Length",
        "        ObjectReference r = refs[i]",
        "        if r && r != ws && !r.IsDisabled() && !r.IsDeleted()",
        "            if r.GetFormID() < 0",
        "                protectedCount += 1",
        "            elseif !r.IsWithinBuildableArea(ws)",
        "                ; outside this settlement",
        "            elseif (r as Actor) != None || r.IsQuestItem()",
        "                protectedCount += 1",
        "            elseif unscrappableKW && r.HasKeyword(unscrappableKW)",
        "                protectedCount += 1",
        "            else",
        "                scrapCount += 1",
        "                if !bDryRun",
        "                    Form bo = r.GetBaseObject()",
        "                    if bo",
        "                        Int low24 = bo.GetFormID() % 16777216",
        "                        Int c1 = GetMatCode1(low24)",
        "                        if c1 >= 0",
        "                            Int m1 = c1 / 100",
        "                            Int q1 = c1 % 100",
        f"                            if m1 >= 0 && m1 < {num_mats}",
        "                                matTotals[m1] = matTotals[m1] + q1",
        "                            endif",
        "                        else",
        "                            matTotals[0] = matTotals[0] + 2",
        "                        endif",
        "                        Int c2 = GetMatCode2(low24)",
        "                        if c2 > 0",
        "                            Int m2 = c2 / 100",
        "                            Int q2 = c2 % 100",
        f"                            if m2 >= 0 && m2 < {num_mats}",
        "                                matTotals[m2] = matTotals[m2] + q2",
        "                            endif",
        "                        endif",
        "                    endif",
        "                    r.DisableNoWait()",
        "                    r.Delete()",
        "                endif",
        "            endif",
        "        endif",
        "        i += 1",
        "    endwhile",
        "",
        "    if bDryRun",
        '        Debug.MessageBox("Smart Scrapper (Dry Run):\\n- Vanilla trash found: " + scrapCount + "\\n- Player-built / protected: " + protectedCount)',
        "    else",
        "        Int corpseCount = CleanAllCorpses(p, ws)",
        '        String tallyText = ""',
    ]

    for midx, (mfid, mname) in enumerate(mat_list):
        lines += [
            f"        if matTotals[{midx}] > 0",
            f'            Form mf{midx} = Game.GetFormFromFile({mfid}, "Fallout4.esm")',
            f"            if mf{midx}",
            f"                ws.AddItem(mf{midx}, matTotals[{midx}], true)",
            "            endif",
            f'            tallyText += "\\n- {mname}: " + matTotals[{midx}]',
            "        endif",
        ]

    lines += [
        '        if tallyText == ""',
        '            tallyText = "\\n(None)"',
        "        endif",
        '        Debug.MessageBox("Smart Scrapper Complete!\\nScrapped: " + scrapCount + " items (Protected: " + protectedCount + ")\\nCorpses removed: " + corpseCount + "\\n\\nMaterials Added to Workbench:" + tallyText)',
        "    endif",
        "EndFunction",
        "",
    ]

    # DeepClean chunked init for CONT + FURN + MISC-Junk
    deep_chunks = (len(deep_entries) + chunk_size - 1) // chunk_size
    for c_idx in range(deep_chunks):
        chunk = deep_entries[c_idx * chunk_size : (c_idx + 1) * chunk_size]
        lines.append(f"Function InitDeepChunk{c_idx}()")
        for esm_name, low24 in chunk:
            lines.append(f'    AddEntry("{esm_name}", {low24})')
        lines.append("EndFunction")
        lines.append("")

    lines.append("Function InitDeepCleanList()")
    lines.append("    if !SmartScrapList")
    lines.append("        return")
    lines.append("    endif")
    lines.append("    SmartScrapList.Revert()")
    for c_idx in range(deep_chunks):
        if c_idx > 0 and c_idx % 3 == 0:
            pct = int((c_idx * 100) / deep_chunks)
            lines.append(f'    Debug.Notification("Smart Scrapper Deep Clean: Indexing ({pct}%)...")')
        lines.append(f"    InitDeepChunk{c_idx}()")
    lines.append("EndFunction")
    lines.append("")

    lines += [
        "Int Function CleanCorpsesByKeyword(Actor p, ObjectReference ws, Int kwFid)",
        '    Keyword kw = Game.GetFormFromFile(kwFid, "Fallout4.esm") as Keyword',
        "    if !kw",
        "        return 0",
        "    endif",
        "    Int cnt = 0",
        "    ObjectReference[] actors = p.FindAllReferencesWithKeyword(kw, 12000.0)",
        "    Int i = 0",
        "    while i < actors.Length",
        "        Actor a = actors[i] as Actor",
        "        if a && a != p && a.IsDead() && !a.IsDisabled() && !a.IsDeleted() && a.IsWithinBuildableArea(ws) && !a.IsEssential()",
        "            a.DisableNoWait()",
        "            a.Delete()",
        "            cnt += 1",
        "        endif",
        "        i += 1",
        "    endwhile",
        "    return cnt",
        "EndFunction",
        "",
        "Int Function CleanAllCorpses(Actor p, ObjectReference ws)",
        "    Int corpseCount = 0",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x0006B4F2)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x00013794)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x00013795)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x00013798)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x0002CB73)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x0002866C)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x0002CB71)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x000B2BF3)",
        "    corpseCount += CleanCorpsesByKeyword(p, ws, 0x000EAFB7)",
        "    return corpseCount",
        "EndFunction",
        "",
        "Function RunDeepClean()",
        '    Debug.Notification("Smart Scrapper: Starting Deep Clean...")',
        "    ObjectReference ws = FindActiveWorkshop()",
        "    if !ws",
        '        Debug.MessageBox("Smart Scrapper: You must be standing inside a settlement build area!")',
        "        return",
        "    endif",
        "    Actor p = Game.GetPlayer()",
        "    Int corpseCount = CleanAllCorpses(p, ws)",
        "    Int objCount = 0",
        "    Int junkCount = 0",
        "    Int protectedCount = 0",
        "    if SmartScrapList",
        "        ScriptVersion = 0",
        "        InitDeepCleanList()",
        '        Keyword unscrappableKW = Game.GetFormFromFile(0x001CC46A, "Fallout4.esm") as Keyword',
        '        Keyword wsKW = Game.GetFormFromFile(0x00054BA7, "Fallout4.esm") as Keyword',
        "        ObjectReference[] refs = p.FindAllReferencesOfType(SmartScrapList, 12000.0)",
        "        Int i = 0",
        "        while i < refs.Length",
        "            ObjectReference r = refs[i]",
        "            if r && r != ws && !r.IsDisabled() && !r.IsDeleted()",
        "                if r.GetFormID() < 0",
        "                    protectedCount += 1",
        "                elseif !r.IsWithinBuildableArea(ws)",
        "                    ; outside build area",
        "                elseif (r as Actor) != None || r.IsQuestItem()",
        "                    protectedCount += 1",
        "                elseif (wsKW && r.HasKeyword(wsKW)) || (unscrappableKW && r.HasKeyword(unscrappableKW))",
        "                    protectedCount += 1",
        "                else",
        "                    Form baseObj = r.GetBaseObject()",
        "                    if (baseObj as MiscObject) != None",
        "                        ws.AddItem(baseObj, 1, true)",
        "                        r.DisableNoWait()",
        "                        r.Delete()",
        "                        junkCount += 1",
        "                    else",
        "                        r.DisableNoWait()",
        "                        r.Delete()",
        "                        objCount += 1",
        "                    endif",
        "                endif",
        "            endif",
        "            i += 1",
        "        endwhile",
        "    endif",
        '    Debug.MessageBox("Deep Clean Complete!\\n- Furniture/Containers removed: " + objCount + "\\n- Loose Junk -> Workbench: " + junkCount + "\\n- Dead Corpses removed: " + corpseCount + "\\n- Player-built protected: " + protectedCount)',
        "EndFunction",
        "",
        "Int Function MoveIfQuestDone(Actor p, ObjectReference ws, Int questFid, Int itemFid, String esmName)",
        "    Quest q = Game.GetFormFromFile(questFid, esmName) as Quest",
        "    if !q || !q.IsCompleted()",
        "        return 0",
        "    endif",
        "    Form it = Game.GetFormFromFile(itemFid, esmName)",
        "    if !it",
        "        return 0",
        "    endif",
        "    Int cnt = p.GetItemCount(it)",
        "    if cnt > 0",
        "        p.RemoveItem(it, cnt, true, ws)",
        "    endif",
        "    return cnt",
        "EndFunction",
        "",
        "Function CleanStuckQuestItems()",
        "    ObjectReference ws = FindActiveWorkshop()",
        "    if !ws",
        '        Debug.MessageBox("Smart Scrapper: Stand inside a settlement build area so stuck quest items can be safely moved to your Workbench!")',
        "        return",
        "    endif",
        "    Actor p = Game.GetPlayer()",
        "    Int moved = 0",
        "    ; Cambridge Polymer Labs (DN015) leftover samples",
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x0009BC88, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x000A018C, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x000A018E, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x000A0190, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x0009C2CB, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x000A50F5, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x000A50F7, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000284BC, 0x00099CE7, "Fallout4.esm")',
        "    ; Vault 75 (DN143) access cards",
        '    moved += MoveIfQuestDone(p, ws, 0x000FCB15, 0x001A58A6, "Fallout4.esm")',
        '    moved += MoveIfQuestDone(p, ws, 0x000FCB15, 0x001A58A2, "Fallout4.esm")',
        "    ; Far Harbor DiMA's Memories #1-#5 (only once Far Harbor main story is finished)",
        '    Quest fh4 = Game.GetFormFromFile(0x00001B42, "DLCCoast.esm") as Quest',
        '    Quest fh5 = Game.GetFormFromFile(0x00001B43, "DLCCoast.esm") as Quest',
        '    Quest fh6 = Game.GetFormFromFile(0x00001B44, "DLCCoast.esm") as Quest',
        '    Quest fh6a = Game.GetFormFromFile(0x0002127F, "DLCCoast.esm") as Quest',
        "    if fh4 && fh4.IsCompleted() && fh5 && fh5.IsCompleted() && ((fh6 && fh6.IsCompleted()) || (fh6a && fh6a.IsCompleted()))",
        "        Int[] mems = new Int[7]",
        "        mems[0] = 0x0001E3FB",
        "        mems[1] = 0x0001E3FC",
        "        mems[2] = 0x0001E3FD",
        "        mems[3] = 0x0001E711",
        "        mems[4] = 0x0001E712",
        "        mems[5] = 0x00032C52",
        "        mems[6] = 0x00034DF6",
        "        Int mi = 0",
        "        while mi < mems.Length",
        '            Form mf = Game.GetFormFromFile(mems[mi], "DLCCoast.esm")',
        "            if mf",
        "                Int mcnt = p.GetItemCount(mf)",
        "                if mcnt > 0",
        "                    p.RemoveItem(mf, mcnt, true, ws)",
        "                    moved += mcnt",
        "                endif",
        "            endif",
        "            mi += 1",
        "        endwhile",
        "    endif",
        '    Debug.MessageBox("Smart Scrapper: Moved " + moved + " stuck quest item(s) from finished quests into this Workbench!")',
        "EndFunction",
    ]

    OUT_PSC.parent.mkdir(parents=True, exist_ok=True)
    OUT_PSC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PSC}")

    cmd = [
        str(COMPILER),
        "SmartScrapperScript",
        f"-f={FLAGS_FILE}",
        f"-i={IMPORT_DIRS}",
        f"-o={OUT_PEX_DIR}",
        "-op",
    ]
    print("Compiling:", " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("RC:", res.returncode)
    if res.stdout:
        print(res.stdout)
    if res.stderr:
        print(res.stderr)


if __name__ == "__main__":
    main()
