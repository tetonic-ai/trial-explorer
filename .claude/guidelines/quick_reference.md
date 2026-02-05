# Frontend Best Practices - Quick Reference

## 🚫 Avoid "AI Slop" Patterns

- ❌ Generic purple-blue gradients
- ❌ Overuse of glassmorphism
- ❌ AI-generated filler content
- ❌ Generic stock photos
- ❌ Cookie-cutter layouts
- ❌ Vague CTAs ("Learn More")

## ✅ Do This Instead

### Design System First
```css
:root {
  /* 8px spacing scale */
  --space-2: 1rem;
  --space-4: 2rem;
  --space-6: 3rem;

  /* Type scale (1.25 ratio) */
  --text-base: 1rem;
  --text-lg: 1.25rem;
  --text-xl: 1.5625rem;

  /* Brand colors */
  --primary: #2563eb;
  --gray-100: #f3f4f6;
}
```

### Real Content
```html
<!-- ❌ Don't -->
<button>Learn More</button>

<!-- ✅ Do -->
<button>Search Clinical Trials</button>
```

### Performance
- **INP** < 200ms (new 2026 standard)
- **LCP** < 2.5s
- **CLS** < 0.1

### Accessibility
- Contrast ratio 4.5:1 minimum
- Touch targets 44x44px
- Semantic HTML
- ARIA labels where needed
- Keyboard navigation

### Animations
- UI transitions: 100-300ms
- Respect `prefers-reduced-motion`
- Purpose > decoration

## 📋 Pre-Launch Checklist

- [ ] Real content (no lorem ipsum)
- [ ] Mobile responsive (mobile-first)
- [ ] Dark mode implemented
- [ ] Accessibility tested (WCAG 3.0)
- [ ] Performance metrics met
- [ ] Human-edited all AI content
- [ ] Cross-browser tested

## 🔗 Full Manual

See `.claude/guidelines/frontend_best_practices.md` for complete details.
