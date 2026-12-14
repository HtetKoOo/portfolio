"""Build the master resume as both DOCX and PDF from one content source.

Usage:  python build_resume.py [out_dir]
Needs:  pip install python-docx reportlab
"""
import sys
from pathlib import Path

# ---------------------------------------------------------------- content ---

NAME = "HTET KO OO"
TITLE = "Web Developer Intern  |  Available from February 2027"
CONTACT = [
    ("Bangkok, Thailand", None),
    ("htetkooo2532@gmail.com", "mailto:htetkooo2532@gmail.com"),
    ("htetkooo.dev", "https://www.htetkooo.dev"),
    ("github.com/HtetKoOo", "https://github.com/HtetKoOo"),
    ("linkedin.com/in/htet-ko-oo-602913315", "https://www.linkedin.com/in/htet-ko-oo-602913315"),
]

PROFILE = (
    "Third-year Digital Technology Innovation student at Kasem Bundit University (GPA 3.57), "
    "available for a full-time internship from February 2027. I build and deploy full-stack web "
    "applications with Next.js, React, TypeScript, and PostgreSQL, including authentication, "
    "role-based access control, realtime updates, and validated, tested data workflows. "
    "I work in English and enjoy learning through code review and real product work."
)

SKILLS = [
    ("Frontend", "Next.js, React, TypeScript, JavaScript, HTML, CSS, Tailwind CSS, responsive design"),
    ("Backend & data", "PostgreSQL, MySQL, Supabase, Prisma, Drizzle ORM, REST APIs, PHP, Laravel, PromptPay QR payments"),
    ("Auth & security", "Supabase Auth, Better Auth, NextAuth, Row Level Security, role-based access"),
    ("Testing & tools", "Unit testing, Zod validation, Git, GitHub, Vercel, Postman, pnpm"),
    ("Also learning", "Python, Django (ORM and query optimization coursework)"),
    ("Languages", "Burmese (native), English (intermediate)"),
]

PROJECTS = [
    {
        "title": "KBU Canteen  (KBU Hackathon 2026)",
        "link": ("kbu-canteen.vercel.app", "https://kbu-canteen.vercel.app"),
        "tech": "Next.js, TypeScript, Supabase, PostgreSQL",
        "bullets": [
            "Built the full-stack app for a five-person team at KBU Hackathon 2026: campus canteen pre-ordering "
            "with PromptPay QR payments (EMVCo standard, CRC16) and live order tracking for students, shop "
            "owners, and admins.",
            "Enforced prices, totals, and the paid-before-accepted rule in PostgreSQL functions with Row Level "
            "Security, with automatic cancellation of unpaid orders.",
        ],
    },
    {
        "title": "DayFlow",
        "link": ("dayflow.htetkooo.dev", "https://dayflow.htetkooo.dev/demo"),
        "tech": "Next.js, TypeScript, Supabase, PostgreSQL",
        "bullets": [
            "Built a responsive daily-planning PWA with authenticated task workflows, recurring routines, "
            "drag-and-drop scheduling, and Day, 2-day, and Week views.",
            "Secured user data with Supabase Auth and Row Level Security; added realtime updates, Zod "
            "validation, unit tests, and database isolation checks.",
        ],
    },
    {
        "title": "KBU Smart Attendance System",
        "link": ("kbu-smart-attendance.vercel.app", "https://kbu-smart-attendance.vercel.app"),
        "tech": "Next.js, TypeScript, Prisma, PostgreSQL",
        "bullets": [
            "Developed role-based admin, lecturer, and student workflows for attendance, schedules, courses, "
            "enrollments, and reports for a university use case.",
            "Implemented browser-local face-template matching with server-side authorization, schedule and "
            "enrollment validation, and duplicate-safe attendance records.",
        ],
    },
]

MORE_PROJECTS = (
    "Our Little Universe (private couples app with Better Auth, Drizzle, and scheduled emails), "
    "CineMingala (movie discovery with TMDB API), Writing Test App (IELTS practice with student, teacher, "
    "and admin roles), Social Media App (Prisma, NextAuth), Realtime Chat, Fashion Shop. "
    "Case studies and live demos at htetkooo.dev."
)

EDUCATION = {
    "school": "Kasem Bundit University",
    "place": "Bangkok, Thailand",
    "degree": "Bachelor's degree in Digital Technology Innovation  |  Third year  |  GPA 3.57 / 4.00",
}

AVAILABILITY = "Full-time internship from February 2027; flexible on duration. Based in Bangkok."

# ----------------------------------------------------------------- colors ---

INK, MUTED, ACCENT, PANEL = "142735", "526473", "235BCC", "F3F6F8"


# ------------------------------------------------------------------- DOCX ---

def build_docx(path):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    def set_font(run, size, bold=False, color=INK):
        run.font.name = "Arial"
        run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:ascii"), "Arial")
        run._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        run.font.size = Pt(size)
        run.bold = bold
        run.font.color.rgb = RGBColor.from_string(color)

    def add_text(p, text, size=9.2, bold=False, color=INK):
        run = p.add_run(text)
        set_font(run, size, bold, color)
        return run

    def add_link(p, text, url, size, color=MUTED):
        r_id = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
        link = OxmlElement("w:hyperlink")
        link.set(qn("r:id"), r_id)
        run = p.add_run(text)
        set_font(run, size, False, color)
        link.append(run._r)
        p._p.append(link)

    def heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(3)
        add_text(p, text.upper(), 9.2, True, ACCENT)
        p_pr = p._p.get_or_add_pPr()
        borders = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        for k, v in (("val", "single"), ("sz", "6"), ("space", "3"), ("color", ACCENT)):
            bottom.set(qn(f"w:{k}"), v)
        borders.append(bottom)
        p_pr.append(borders)

    def shade(cell):
        props = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), PANEL)
        props.append(shd)

    def bullet(text):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.18)
        p.paragraph_format.first_line_indent = Inches(-0.12)
        p.paragraph_format.space_after = Pt(1)
        add_text(p, text, 8.8)

    doc = Document()
    s = doc.sections[0]
    s.top_margin = s.bottom_margin = Inches(0.45)
    s.left_margin = s.right_margin = Inches(0.62)
    doc.styles["Normal"].font.name = "Arial"
    doc.styles["Normal"].font.size = Pt(9.2)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    add_text(p, NAME, 21, True)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(3)
    add_text(p, TITLE, 10.2, True, ACCENT)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(5)
    for i, (label, url) in enumerate(CONTACT):
        if i:
            add_text(p, "  |  ", 8.5, False, MUTED)
        if url:
            add_link(p, label, url, 8.5)
        else:
            add_text(p, label, 8.5, False, MUTED)

    heading("Profile")
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    add_text(p, PROFILE, 9.0)

    heading("Technical Skills")
    table = doc.add_table(rows=(len(SKILLS) + 1) // 2, cols=2)
    for i, (label, value) in enumerate(SKILLS):
        cell = table.cell(i // 2, i % 2)
        shade(cell)
        cp = cell.paragraphs[0]
        cp.paragraph_format.space_after = Pt(0)
        add_text(cp, label + ": ", 8.4, True)
        add_text(cp, value, 8.4, False, MUTED)

    heading("Selected Projects")
    for proj in PROJECTS:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(1)
        add_text(p, proj["title"], 10, True)
        add_text(p, "  |  " + proj["tech"] + "  |  ", 8.5, False, MUTED)
        add_link(p, proj["link"][0], proj["link"][1], 8.5, ACCENT)
        for b in proj["bullets"]:
            bullet(b)
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(3)
    add_text(p, "More projects: ", 8.8, True)
    add_text(p, MORE_PROJECTS, 8.8, False, MUTED)

    heading("Education")
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
    add_text(p, EDUCATION["school"], 9.5, True)
    add_text(p, "  |  " + EDUCATION["place"], 8.8, False, MUTED)
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
    add_text(p, EDUCATION["degree"], 8.9, False, MUTED)

    heading("Availability")
    p = doc.add_paragraph()
    add_text(p, AVAILABILITY, 8.9)

    doc.core_properties.title = "Htet Ko Oo Resume"
    doc.core_properties.author = "Htet Ko Oo"
    doc.save(path)


# -------------------------------------------------------------------- PDF ---

def build_pdf(path):
    from reportlab.lib.colors import HexColor
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (HRFlowable, ListFlowable, ListItem, Paragraph,
                                    SimpleDocTemplate, Spacer, Table, TableStyle)

    ink, muted, accent = HexColor("#" + INK), HexColor("#" + MUTED), HexColor("#" + ACCENT)
    F, FB = "Helvetica", "Helvetica-Bold"

    def st(size, font=F, color=ink, align=0, lead=None, after=0, before=0):
        return ParagraphStyle("s", fontName=font, fontSize=size, textColor=color, alignment=align,
                              leading=lead or size * 1.3, spaceAfter=after, spaceBefore=before)

    def a(label, url, color=MUTED):
        return f'<a href="{url}" color="#{color}">{label}</a>'

    def heading(text):
        return [Paragraph(text.upper(), st(9.2, FB, accent, before=8, after=2)),
                HRFlowable(width="100%", thickness=0.8, color=accent, spaceAfter=4)]

    story = [
        Paragraph(NAME, st(21, FB, ink, TA_CENTER, lead=25, after=2)),
        Paragraph(TITLE, st(10.2, FB, accent, TA_CENTER, after=3)),
        Paragraph("  |  ".join(a(l, u) if u else l for l, u in CONTACT),
                  st(8.5, F, muted, TA_CENTER, after=2)),
    ]
    story += heading("Profile") + [Paragraph(PROFILE, st(9, lead=12.2))]

    story += heading("Technical Skills")
    cell = st(8.4, lead=11)
    cells = [Paragraph(f'<font name="{FB}">{l}:</font> <font color="#{MUTED}">{v}</font>', cell)
             for l, v in SKILLS]
    rows = [cells[i:i + 2] for i in range(0, len(cells), 2)]
    t = Table(rows, colWidths=["50%", "50%"])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#" + PANEL)),
        ("LINEBELOW", (0, 0), (-1, -2), 2, HexColor("#FFFFFF")),
        ("LINEAFTER", (0, 0), (0, -1), 2, HexColor("#FFFFFF")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(t)

    story += heading("Selected Projects")
    bullet_style = st(8.8, lead=11.6)
    for proj in PROJECTS:
        story.append(Paragraph(
            f'<font name="{FB}" size="10">{proj["title"]}</font>'
            f'<font color="#{MUTED}" size="8.5">  |  {proj["tech"]}  |  </font>'
            f'<font size="8.5">{a(proj["link"][0], proj["link"][1], ACCENT)}</font>',
            st(10, before=4, after=1)))
        story.append(ListFlowable(
            [ListItem(Paragraph(b, bullet_style), leftIndent=11) for b in proj["bullets"]],
            bulletType="bullet", start="•", bulletFontSize=7, leftIndent=11))
    story.append(Paragraph(
        f'<font name="{FB}">More projects:</font> <font color="#{MUTED}">{MORE_PROJECTS}</font>',
        st(8.8, lead=11.6, before=5)))

    story += heading("Education")
    story.append(Paragraph(
        f'<font name="{FB}" size="9.5">{EDUCATION["school"]}</font>'
        f'<font color="#{MUTED}">  |  {EDUCATION["place"]}</font>', st(8.8, after=1)))
    story.append(Paragraph(EDUCATION["degree"], st(8.9, color=muted)))

    story += heading("Availability")
    story.append(Paragraph(AVAILABILITY, st(8.9)))

    doc = SimpleDocTemplate(str(path), pagesize=A4, title="Htet Ko Oo Resume", author="Htet Ko Oo",
                            leftMargin=0.62 * inch, rightMargin=0.62 * inch,
                            topMargin=0.45 * inch, bottomMargin=0.45 * inch)
    doc.build(story)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    build_docx(out / "Htet-Ko-Oo-Resume.docx")
    build_pdf(out / "Htet-Ko-Oo-Resume.pdf")
    print("Wrote", out / "Htet-Ko-Oo-Resume.docx", "and", out / "Htet-Ko-Oo-Resume.pdf")
