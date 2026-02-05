# Betaworks Design System
## Style Guide for Reskinning Streamlit Apps

---

## 1. Typography

### Font Stack

**Primary Font:** Work Sans (Google Fonts)

```css
@import url('https://fonts.googleapis.com/css2?family=Work+Sans:wght@100;200;300;400;500;600;700;800;900&display=swap');
```

**Fallback:** `sans-serif`

### Font Weights Used

| Weight | Name | Usage |
|--------|------|-------|
| 300 | Light | Body text, buttons, headings (primary) |
| 400 | Regular | Navigation links, some body text |
| 500 | Medium | Section labels (uppercase), FAQ questions |

### Type Scale

| Element | Size | Weight | Line Height | Letter Spacing | Notes |
|---------|------|--------|-------------|----------------|-------|
| H1 | 42px | 300 | 1.1 (46.2px) | -1px | Page titles |
| H2 | 32px | 300 | 1.1 (35.2px) | -1px | Section headings |
| H3 | 24px | 300-400 | 1.2 (28.8px) | -1px | Subheadings |
| H4 (Label) | 18px | 500 | 1.2 (21.6px) | normal | Section labels, UPPERCASE |
| Body | 16px | 300 | 1.2 (19.2px) | normal | Paragraphs |
| Body Large | 20px | 300 | 1.2 (24px) | normal | Featured text |
| Nav Links | 28px | 400 | - | normal | Main navigation |
| Button Text | 16px | 300 | - | normal | CTA buttons |
| Small/Caption | 14px | 300 | - | normal | Form labels, fine print |

### Key Typography Patterns

```css
/* Negative letter-spacing on headings creates tighter, more refined look */
h1, h2, h3 {
  letter-spacing: -1px;
  font-weight: 300;
}

/* Section labels are uppercase, medium weight */
.section-label {
  font-size: 18px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: normal;
}
```

---

## 2. Color Palette

### Core Colors

```css
:root {
  /* Text Colors */
  --text-primary: rgb(40, 40, 40);      /* #282828 - Headings, CTAs */
  --text-body: rgb(51, 51, 51);         /* #333333 - Body text */
  --text-inverted: rgb(255, 255, 255);  /* White - On dark backgrounds */
  --text-muted: rgba(255, 255, 255, 0.65); /* Muted white text */
  
  /* Background Colors */
  --bg-primary: rgb(255, 255, 255);     /* White - Page background */
  --bg-footer: rgb(97, 123, 107);       /* #617B6B - Sage/olive green footer */
  --bg-dark: rgb(26, 27, 31);           /* #1A1B1F - Dark UI elements */
  --bg-card: rgb(221, 221, 221);        /* #DDDDDD - Card backgrounds */
  --bg-overlay: rgba(43, 43, 43, 0.5);  /* Semi-transparent dark overlay */
  
  /* Accent Colors */
  --accent-primary: rgba(254, 178, 51, 0.65);  /* #FEB233 @ 65% - Yellow/orange CTA */
  --accent-border: rgb(255, 193, 89);          /* #FFC159 - CTA border */
  --accent-secondary: rgb(75, 32, 198);        /* #4B20C6 - Purple (links) */
  
  /* Border Colors */
  --border-light: rgb(141, 141, 141);   /* #8D8D8D - Secondary buttons */
  --border-dark: rgb(0, 0, 0);          /* Black - Cards, emphasis */
  --border-input: rgb(166, 177, 191);   /* #A6B1BF - Form inputs */
  
  /* Divider Color */
  --divider: rgb(97, 123, 107);         /* Same as footer - 2px lines */
}
```

### Color Usage

| Element | Background | Text | Border |
|---------|------------|------|--------|
| Page | `--bg-primary` | `--text-body` | - |
| Primary CTA | `--accent-primary` | `--text-primary` | `--accent-border` |
| Secondary Button | transparent | `--text-primary` | `--border-light` |
| Card/Testimonial | `--bg-card` | `--text-body` | `--border-dark` (2px) |
| Footer | `--bg-footer` | `--text-inverted` | - |
| Section Divider | `--divider` | - | - (solid 2px line) |
| Input Field | `--bg-primary` | `--text-body` | `--border-input` |

---

## 3. Spacing System

### Base Unit: 10px

```css
:root {
  --space-1: 10px;
  --space-2: 20px;
  --space-3: 30px;
  --space-4: 40px;
  --space-6: 60px;
}
```

### Common Spacing Patterns

| Context | Padding/Margin |
|---------|----------------|
| Section vertical padding | 40px top/bottom |
| Container horizontal padding | 140px (desktop) |
| Card padding | 30px 20px |
| Button padding | 10px 30px |
| Nav link padding | 20px |
| Input padding | 12px 16px |
| Between sections | 40px - 60px margin |

### Container Widths

```css
.container {
  max-width: 1080px;
  margin: 0 auto;
}

.container-narrow {
  max-width: 940px;
}
```

---

## 4. Components

### Primary CTA Button (Yellow)

```css
.btn-primary {
  background-color: rgba(254, 178, 51, 0.65);
  border: 1px solid rgb(255, 193, 89);
  border-radius: 8px;
  color: rgb(40, 40, 40);
  font-family: 'Work Sans', sans-serif;
  font-size: 16px;
  font-weight: 300;
  padding: 10px 30px;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  transition: 0.2s;
  cursor: pointer;
}

.btn-primary:hover {
  background-color: rgba(254, 178, 51, 0.85);
}
```

### Secondary Button (Outline)

```css
.btn-secondary {
  background-color: transparent;
  border: 1px solid rgb(141, 141, 141);
  border-radius: 0;  /* Sharp corners */
  color: rgb(40, 40, 40);
  font-family: 'Work Sans', sans-serif;
  font-size: 16px;
  font-weight: 300;
  padding: 10px 30px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  transition: 0.2s;
  cursor: pointer;
}

.btn-secondary:hover {
  border-color: rgb(40, 40, 40);
}

/* Arrow icon inside button */
.btn-secondary::after {
  content: '→';
  font-size: 16px;
}
```

### Text Link

```css
a {
  color: rgb(51, 51, 51);
  text-decoration: none;
  transition: color 0.2s;
}

a:hover {
  color: rgb(40, 40, 40);
}

/* Underlined link variant */
a.underline {
  text-decoration: underline;
}
```

### Card / Testimonial Block

```css
.card {
  background-color: rgb(221, 221, 221);
  border: 2px solid rgb(0, 0, 0);
  border-radius: 0;  /* Sharp corners */
  padding: 30px 20px;
}

.card-quote {
  font-size: 20px;
  font-weight: 300;
  line-height: 1.2;
  color: rgb(51, 51, 51);
  font-style: normal;  /* NOT italic */
}
```

### Input Field

```css
input[type="text"],
input[type="email"],
textarea {
  background-color: rgb(255, 255, 255);
  border: 1px solid rgb(166, 177, 191);
  border-radius: 4px;
  padding: 12px 16px;
  font-family: 'Work Sans', sans-serif;
  font-size: 14px;
  color: rgb(51, 51, 51);
  width: 100%;
}

input:focus,
textarea:focus {
  outline: none;
  border-color: rgb(40, 40, 40);
}

/* Submit button attached to input */
.input-group {
  display: flex;
}

.input-group input {
  border-radius: 4px 0 0 4px;
}

.input-group button {
  background-color: rgb(26, 27, 31);
  border: none;
  border-radius: 0 4px 4px 0;
  color: white;
  padding: 9px 15px;
  cursor: pointer;
}
```

### Section Divider

```css
.divider {
  height: 2px;
  background-color: rgb(97, 123, 107);
  border: none;
  width: 100%;
  margin: 40px 0;
}

/* Divider with label */
.divider-labeled {
  display: flex;
  align-items: center;
  gap: 20px;
}

.divider-labeled span {
  font-size: 18px;
  font-weight: 500;
  text-transform: uppercase;
  white-space: nowrap;
}

.divider-labeled::after {
  content: '';
  flex: 1;
  height: 2px;
  background-color: rgb(97, 123, 107);
}
```

### Footer

```css
footer {
  background-color: rgb(97, 123, 107);
  color: white;
  padding: 60px;
}

footer a {
  color: white;
  text-decoration: none;
  transition: opacity 0.2s;
}

footer a:hover {
  opacity: 0.8;
}
```

---

## 5. Streamlit-Specific CSS Overrides

Create a file `style.css` and inject it using `st.markdown`:

```python
import streamlit as st

def load_css():
    st.markdown("""
    <style>
    /* Import Work Sans font */
    @import url('https://fonts.googleapis.com/css2?family=Work+Sans:wght@100;200;300;400;500;600;700&display=swap');
    
    /* Reset Streamlit defaults */
    .stApp {
        font-family: 'Work Sans', sans-serif;
        background-color: #ffffff;
        color: #333333;
    }
    
    /* Main container */
    .main .block-container {
        max-width: 1080px;
        padding: 40px 20px;
    }
    
    /* Headers */
    h1 {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 42px !important;
        font-weight: 300 !important;
        letter-spacing: -1px !important;
        line-height: 1.1 !important;
        color: #282828 !important;
    }
    
    h2 {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 32px !important;
        font-weight: 300 !important;
        letter-spacing: -1px !important;
        line-height: 1.1 !important;
        color: #282828 !important;
    }
    
    h3 {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 24px !important;
        font-weight: 300 !important;
        letter-spacing: -1px !important;
        line-height: 1.2 !important;
        color: #282828 !important;
    }
    
    /* Section labels */
    .section-label {
        font-size: 18px;
        font-weight: 500;
        text-transform: uppercase;
        color: #000000;
        margin-bottom: 10px;
    }
    
    /* Paragraph text */
    p, .stMarkdown p {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 300 !important;
        line-height: 1.2 !important;
        color: #282828 !important;
    }
    
    /* Primary button (Streamlit default buttons) */
    .stButton > button {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 300 !important;
        background-color: rgba(254, 178, 51, 0.65) !important;
        border: 1px solid rgb(255, 193, 89) !important;
        border-radius: 8px !important;
        color: #282828 !important;
        padding: 10px 30px !important;
        transition: 0.2s !important;
    }
    
    .stButton > button:hover {
        background-color: rgba(254, 178, 51, 0.85) !important;
        border: 1px solid rgb(255, 193, 89) !important;
    }
    
    /* Secondary button variant */
    .stButton.secondary > button {
        background-color: transparent !important;
        border: 1px solid #8d8d8d !important;
        border-radius: 0 !important;
    }
    
    .stButton.secondary > button:hover {
        border-color: #282828 !important;
    }
    
    /* Text inputs */
    .stTextInput > div > div > input,
    .stTextArea textarea {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 14px !important;
        border: 1px solid #a6b1bf !important;
        border-radius: 4px !important;
        padding: 12px 16px !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea textarea:focus {
        border-color: #282828 !important;
        box-shadow: none !important;
    }
    
    /* Select boxes */
    .stSelectbox > div > div {
        font-family: 'Work Sans', sans-serif !important;
        border: 1px solid #a6b1bf !important;
        border-radius: 4px !important;
    }
    
    /* Sidebar */
    .css-1d391kg, [data-testid="stSidebar"] {
        background-color: #ffffff;
    }
    
    /* Expander (for FAQ-style sections) */
    .streamlit-expanderHeader {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 24px !important;
        font-weight: 300 !important;
        color: #000000 !important;
        background-color: transparent !important;
        border-bottom: 1px solid #000000 !important;
    }
    
    /* Divider */
    hr {
        height: 2px !important;
        background-color: #617b6b !important;
        border: none !important;
    }
    
    /* Remove default Streamlit link styling */
    a {
        color: #333333 !important;
        text-decoration: none !important;
    }
    
    a:hover {
        color: #282828 !important;
    }
    
    /* Metrics - restyle to match Betaworks */
    [data-testid="stMetricValue"] {
        font-family: 'Work Sans', sans-serif !important;
        font-size: 32px !important;
        font-weight: 300 !important;
        color: #282828 !important;
    }
    
    /* Dataframes/Tables */
    .stDataFrame {
        border: 2px solid #000000 !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }
    
    .stTabs [data-baseweb="tab"] {
        font-family: 'Work Sans', sans-serif !important;
        font-weight: 400 !important;
        font-size: 16px !important;
        color: #333333 !important;
        background-color: transparent !important;
        border-bottom: 2px solid transparent !important;
        padding: 10px 0 !important;
    }
    
    .stTabs [aria-selected="true"] {
        border-bottom: 2px solid #000000 !important;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom card component */
    .betaworks-card {
        background-color: #dddddd;
        border: 2px solid #000000;
        padding: 30px 20px;
        margin: 20px 0;
    }
    
    /* Custom CTA banner */
    .cta-banner {
        background-color: rgba(254, 178, 51, 0.65);
        border: 1px solid rgb(255, 193, 89);
        border-radius: 8px;
        padding: 10px 30px;
        text-align: center;
        margin: 20px 0;
    }
    
    /* Footer styling */
    .custom-footer {
        background-color: #617b6b;
        color: white;
        padding: 60px 40px;
        margin-top: 60px;
        margin-left: -100vw;
        margin-right: -100vw;
        padding-left: calc(100vw - 50%);
        padding-right: calc(100vw - 50%);
    }
    
    .custom-footer a {
        color: white !important;
    }
    </style>
    """, unsafe_allow_html=True)
```

---

## 6. Component Patterns for Streamlit

### Section with Label

```python
def section_with_label(label: str, content: str):
    st.markdown(f"""
    <div style="display: flex; align-items: center; gap: 20px; margin: 40px 0 20px 0;">
        <span style="font-size: 18px; font-weight: 500; text-transform: uppercase; white-space: nowrap;">{label}</span>
        <div style="flex: 1; height: 2px; background-color: #617b6b;"></div>
    </div>
    """, unsafe_allow_html=True)
```

### Card Component

```python
def card(content: str, source: str = None):
    source_html = f'<p style="margin-top: 20px; font-weight: 500;">{source}</p>' if source else ''
    st.markdown(f"""
    <div class="betaworks-card">
        <p style="font-size: 20px; font-weight: 300; line-height: 1.2; margin: 0;">"{content}"</p>
        {source_html}
    </div>
    """, unsafe_allow_html=True)
```

### CTA Banner

```python
def cta_banner(text: str, link: str = None):
    st.markdown(f"""
    <div class="cta-banner">
        <span style="font-size: 16px; font-weight: 300; color: #282828;">
            {text} →
        </span>
    </div>
    """, unsafe_allow_html=True)
```

### Footer

```python
def footer():
    st.markdown("""
    <div class="custom-footer">
        <div style="display: flex; justify-content: space-between; flex-wrap: wrap; gap: 40px;">
            <div>
                <h3 style="color: white; font-weight: 400; margin-bottom: 20px;">Your Brand</h3>
                <p style="color: rgba(255,255,255,0.8);">© 2025 Your Company. All rights reserved</p>
            </div>
            <div>
                <p style="color: white; margin-bottom: 10px;">Sign up for updates</p>
                <div style="display: flex;">
                    <input type="email" placeholder="Enter email" style="padding: 12px 16px; border: 1px solid #a6b1bf; border-radius: 4px 0 0 4px; font-size: 14px;">
                    <button style="background: #1a1b1f; color: white; border: none; border-radius: 0 4px 4px 0; padding: 12px 16px; cursor: pointer;">→</button>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
```

---

## 7. Design Principles Summary

1. **Light & Airy**: Lots of white space, light font weights (300 primary)
2. **Tight Headlines**: Negative letter-spacing (-1px) on all headings
3. **Sharp vs Soft**: Primary CTAs have rounded corners (8px), secondary buttons are sharp (0px)
4. **Muted Accent**: Yellow/orange CTA at 65% opacity - not harsh
5. **Black Borders**: Cards and emphasis elements use solid 2px black borders
6. **Sage Green Accents**: Footer and dividers use the distinctive sage/olive green (#617B6B)
7. **Minimal Decoration**: No shadows except subtle ones on overlays
8. **Uppercase Labels**: Section labels are uppercase, medium weight (500)
9. **No Bold Headlines**: All headings use font-weight 300 (light)
10. **Generous Spacing**: 40-60px between major sections

---

## 8. File Downloads

### Google Fonts Link
```html
<link href="https://fonts.googleapis.com/css2?family=Work+Sans:wght@100;200;300;400;500;600;700;800;900&display=swap" rel="stylesheet">
```

### Original CSS Source
```
https://cdn.prod.website-files.com/6022fac80367ca7c9121c178/css/betaworkss-fabulous-project.webflow.shared.1d75dd11b.css
```

---

## Quick Reference Cheat Sheet

```
COLORS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Primary CTA BG:    rgba(254, 178, 51, 0.65)
Primary CTA Border: #FFC159
Text Primary:       #282828
Text Body:          #333333
Footer/Divider:     #617B6B
Card Border:        #000000 (2px)
Secondary Border:   #8D8D8D
Input Border:       #A6B1BF

TYPOGRAPHY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Font:               Work Sans
H1:                 42px / 300 / -1px
H2:                 32px / 300 / -1px
H3:                 24px / 300 / -1px
Label:              18px / 500 / UPPERCASE
Body:               16px / 300
Nav:                28px / 400

SPACING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Max Width:          1080px
Section Padding:    40px
Card Padding:       30px 20px
Button Padding:     10px 30px
Input Padding:      12px 16px

BORDERS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Primary CTA:        8px radius
Secondary Button:   0px radius (sharp)
Cards:              0px radius, 2px solid black
Inputs:             4px radius
Divider:            2px solid #617B6B
```
