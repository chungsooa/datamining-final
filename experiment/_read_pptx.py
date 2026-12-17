from pptx import Presentation
from pptx.util import Emu
p = Presentation(r"C:\Users\DS\Downloads\w4-2-visualization_with_coding_agent.pptx")
print("slide size:", p.slide_width, p.slide_height, p.slide_width/914400, "x", p.slide_height/914400)
for i, s in enumerate(p.slides, 1):
    print(f"\n===== SLIDE {i} (layout={s.slide_layout.name}) =====")
    for sh in s.shapes:
        t = sh.shape_type
        print(f"  [{sh.shape_id}] {sh.name} | {t} | pos=({Emu(sh.left).inches:.2f},{Emu(sh.top).inches:.2f}) size=({Emu(sh.width).inches:.2f}x{Emu(sh.height).inches:.2f})")
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                txt = "".join(r.text for r in para.runs)
                if txt.strip():
                    print(f"       lvl{para.level}: {txt}")
        if sh.has_table:
            tbl = sh.table
            print(f"       TABLE {len(tbl.rows)}x{len(tbl.columns)}")
            for r in tbl.rows:
                print("        | " + " | ".join(c.text for c in r.cells))
    if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip():
        print("  NOTES:", s.notes_slide.notes_text_frame.text.strip()[:2000])
