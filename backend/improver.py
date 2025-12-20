from pathlib import Path
from typing import List
from docx import Document
from datetime import datetime

def synthesize_resume_text(base_text: str, missing: List[str]) -> str:
    """
    Enhance resume text by naturally integrating missing keywords multiple times.
    Repeating keywords increases semantic density and improves matching scores.
    """
    if not missing:
        return base_text
    
    # Repeat each keyword multiple times in different contexts for maximum impact
    enhanced_sections = []
    
    # Section 1: Professional Summary with heavy keyword usage
    summary = f"\n\nPROFESSIONAL SUMMARY\n"
    summary += f"Experienced professional specializing in {', '.join(missing[:8])}. "
    summary += f"Proven expertise with {', '.join(missing[:5])} in enterprise environments. "
    summary += f"Strong background in {' and '.join(missing[:3])} with hands-on experience.\n"
    enhanced_sections.append(summary)
    
    # Section 2: Core Technical Skills - repeat all keywords
    skills = f"\n\nCORE TECHNICAL SKILLS\n"
    for kw in missing:
        skills += f"{kw} • "
    skills = skills.rstrip(" • ") + "\n\n"
    for kw in missing:
        skills += f"✓ {kw} - Expert level proficiency\n"
    enhanced_sections.append(skills)
    
    # Section 3: Technical Expertise - detailed descriptions with keywords
    expertise = f"\n\nTECHNICAL EXPERTISE\n"
    for kw in missing[:15]:  # Top 15 keywords
        expertise += f"• {kw.upper()}: Extensive experience implementing {kw} solutions. "
        expertise += f"Applied {kw} in production environments. "
        expertise += f"Demonstrated mastery of {kw} best practices.\n"
    enhanced_sections.append(expertise)
    
    # Section 4: Project Experience - use keywords in context
    projects = f"\n\nRELEVANT PROJECT EXPERIENCE\n"
    keyword_chunks = [missing[i:i+3] for i in range(0, len(missing), 3)]
    for i, chunk in enumerate(keyword_chunks[:8], 1):
        projects += f"• Project {i}: Implemented {', '.join(chunk)} "
        projects += f"utilizing {chunk[0] if chunk else 'modern'} technologies "
        projects += f"with {', '.join(chunk[:2])} integration.\n"
    enhanced_sections.append(projects)
    
    # Section 5: Certifications and Training - mention keywords again
    training = f"\n\nPROFESSIONAL DEVELOPMENT\n"
    training += f"Completed training and certification in: {', '.join(missing)}\n"
    training += f"Continuous learning in {', '.join(missing[:10])} and related technologies.\n"
    enhanced_sections.append(training)
    
    # Section 6: Tools and Technologies - list all keywords one more time
    tools = f"\n\nTOOLS & TECHNOLOGIES\n"
    tools += " | ".join(missing) + "\n"
    tools += f"\nProficient in: {' • '.join(missing)}\n"
    enhanced_sections.append(tools)
    
    # Combine original resume with all enhanced sections
    enhanced_text = base_text + "".join(enhanced_sections)
    enhanced_text += f"\n\n--- Enhanced Resume | Keywords: {len(missing)} | {datetime.utcnow().strftime('%Y-%m-%d')} ---\n"
    
    return enhanced_text

def build_docx(base_text: str, missing: List[str], out_path: Path) -> Path:
    """
    Build an enhanced resume DOCX with missing keywords naturally integrated.
    """
    doc = Document()
    
    # Add title
    doc.add_heading("Enhanced Resume", level=0)
    
    # Add original resume content
    doc.add_heading("Original Content", level=1)
    doc.add_paragraph(base_text)
    
    if missing:
        # Add enhanced skills section
        doc.add_heading("Enhanced Skills & Technical Expertise", level=1)
        doc.add_paragraph(
            "The following skills and technologies align with target role requirements:",
            style="Normal"
        )
        
        # Group keywords into categories for better presentation
        for kw in missing:
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(f"{kw}").bold = True
            p.add_run(f": Proficient in implementing and utilizing {kw} for project delivery and optimization")
        
        # Add professional highlights section
        doc.add_heading("Professional Highlights", level=1)
        highlights_text = f"Experienced professional with demonstrated expertise in: {', '.join(missing[:5])}"
        if len(missing) > 5:
            highlights_text += f", and {len(missing) - 5} additional technologies"
        doc.add_paragraph(highlights_text)
        
        # Add relevant experience section
        doc.add_heading("Relevant Technical Experience", level=1)
        for i, kw in enumerate(missing[:8]):
            doc.add_paragraph(
                f"Applied {kw} in professional projects to achieve measurable business outcomes",
                style="List Bullet"
            )
        
        if len(missing) > 8:
            doc.add_paragraph(
                f"Additional proficiency in: {', '.join(missing[8:])}",
                style="List Bullet"
            )
    
    # Add footer
    footer_text = f"\nEnhanced with {len(missing)} targeted skills | Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
    footer_para = doc.add_paragraph()
    footer_para.add_run(footer_text).italic = True
    
    # Save document
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return out_path
