# UI Design Specification - Clinical Documentation Assistant

## Overview
This document provides detailed design specifications for the Clinical Documentation Assistant user interface.

---

## 1. Design System

### Color Palette

#### Primary Colors
- **Primary Blue**: `#2563EB` - Main actions, headers, links
- **Primary Blue Hover**: `#1D4ED8` - Hover states
- **Primary Blue Light**: `#DBEAFE` - Backgrounds, highlights

#### Semantic Colors
- **Success Green**: `#10B981` - Validation passed, approved actions
- **Success Green Light**: `#D1FAE5` - Success backgrounds
- **Warning Yellow**: `#F59E0B` - Items requiring review
- **Warning Yellow Light**: `#FEF3C7` - Warning backgrounds
- **Danger Red**: `#EF4444` - Validation failed, rejected
- **Danger Red Light**: `#FEE2E2` - Error backgrounds

#### Neutral Colors
- **Gray 900**: `#1F2937` - Primary text
- **Gray 700**: `#374151` - Secondary text
- **Gray 500**: `#6B7280` - Tertiary text, placeholders
- **Gray 300**: `#D1D5DB` - Borders, dividers
- **Gray 100**: `#F3F4F6` - Background
- **White**: `#FFFFFF` - Cards, surfaces

### Typography

#### Font Family
- **Primary**: `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif`
- **Monospace**: `'SF Mono', Monaco, 'Cascadia Code', 'Roboto Mono', Consolas, monospace`

#### Font Sizes
- **H1**: 32px / 2rem - Page titles
- **H2**: 24px / 1.5rem - Section headers
- **H3**: 20px / 1.25rem - Card titles
- **H4**: 18px / 1.125rem - Subsection headers
- **Body**: 16px / 1rem - Main content
- **Small**: 14px / 0.875rem - Secondary content
- **Tiny**: 12px / 0.75rem - Labels, badges

#### Font Weights
- **Regular**: 400 - Body text
- **Medium**: 500 - Emphasis, labels
- **Semibold**: 600 - Headers, buttons
- **Bold**: 700 - Strong emphasis

#### Line Heights
- **Tight**: 1.25 - Headers
- **Normal**: 1.5 - Body text
- **Relaxed**: 1.75 - Long-form content

### Spacing Scale
- **xs**: 4px
- **sm**: 8px
- **md**: 16px
- **lg**: 24px
- **xl**: 32px
- **2xl**: 48px
- **3xl**: 64px

### Border Radius
- **Small**: 4px - Badges, small elements
- **Medium**: 6px - Buttons, inputs
- **Large**: 8px - Cards, modals
- **Full**: 9999px - Pills, circular elements

### Shadows
- **Small**: `0 1px 3px rgba(0,0,0,0.1)` - Cards
- **Medium**: `0 4px 12px rgba(0,0,0,0.15)` - Hover states
- **Large**: `0 10px 40px rgba(0,0,0,0.2)` - Modals

---

## 2. Component Specifications

### Buttons

#### Primary Button
```css
background: #2563EB
color: #FFFFFF
padding: 10px 20px
border-radius: 6px
font-size: 14px
font-weight: 500
hover: background #1D4ED8
```

#### Secondary Button
```css
background: #6B7280
color: #FFFFFF
padding: 10px 20px
border-radius: 6px
font-size: 14px
font-weight: 500
```

#### Success Button
```css
background: #10B981
color: #FFFFFF
padding: 10px 20px
border-radius: 6px
font-size: 14px
font-weight: 500
```

#### Danger Button
```css
background: #EF4444
color: #FFFFFF
padding: 10px 20px
border-radius: 6px
font-size: 14px
font-weight: 500
```

### Cards

#### Standard Card
```css
background: #FFFFFF
border-radius: 8px
padding: 24px
box-shadow: 0 1px 3px rgba(0,0,0,0.1)
```

#### Hover Card (Feature Cards)
```css
background: #FFFFFF
border-radius: 8px
padding: 24px
box-shadow: 0 1px 3px rgba(0,0,0,0.1)
transition: transform 0.2s, box-shadow 0.2s
hover: transform translateY(-4px)
hover: box-shadow 0 4px 12px rgba(0,0,0,0.15)
```

### Form Elements

#### Text Input / Textarea
```css
width: 100%
padding: 12px
border: 1px solid #D1D5DB
border-radius: 6px
font-size: 14px
focus: border-color #2563EB
focus: box-shadow 0 0 0 3px rgba(37, 99, 235, 0.1)
```

#### Checkbox
```css
width: 18px
height: 18px
border: 2px solid #D1D5DB
border-radius: 4px
checked: background #2563EB
checked: border-color #2563EB
```

### Badges

#### Success Badge
```css
background: #D1FAE5
color: #065F46
padding: 4px 12px
border-radius: 12px
font-size: 12px
font-weight: 500
```

#### Warning Badge
```css
background: #FEF3C7
color: #92400E
padding: 4px 12px
border-radius: 12px
font-size: 12px
font-weight: 500
```

#### Danger Badge
```css
background: #FEE2E2
color: #991B1B
padding: 4px 12px
border-radius: 12px
font-size: 12px
font-weight: 500
```

### Alerts / Banners

#### Warning Banner
```css
background: #FEF3C7
border: 2px solid #F59E0B
border-radius: 8px
padding: 16px
display: flex
align-items: center
gap: 12px
```

#### Success Banner
```css
background: #D1FAE5
border: 2px solid #10B981
border-radius: 8px
padding: 16px
```

#### Error Banner
```css
background: #FEE2E2
border: 2px solid #EF4444
border-radius: 8px
padding: 16px
```

---

## 3. Layout Specifications

### Grid System
- **Container Max Width**: 1200px
- **Gutter**: 20px
- **Columns**: 12-column grid
- **Breakpoints**:
  - Mobile: < 768px
  - Tablet: 768px - 1024px
  - Desktop: > 1024px

### Header
- **Height**: 64px
- **Background**: Primary Blue (#2563EB)
- **Color**: White
- **Padding**: 20px
- **Shadow**: 0 2px 4px rgba(0,0,0,0.1)

### Content Area
- **Max Width**: 1200px
- **Padding**: 20px
- **Background**: Gray 100 (#F3F4F6)

---

## 4. Interaction States

### Hover States
- **Buttons**: Darken by 10%
- **Cards**: Lift 4px, increase shadow
- **Links**: Underline, darken color

### Focus States
- **Inputs**: Blue border, subtle shadow
- **Buttons**: Blue outline
- **Links**: Blue outline

### Active States
- **Buttons**: Darken by 15%, scale 98%
- **Tabs**: Blue bottom border

### Disabled States
- **Opacity**: 50%
- **Cursor**: not-allowed
- **Background**: Gray 300

---

## 5. Iconography

### Icon Set
Use consistent icon set (recommended: Heroicons, Feather Icons, or Material Icons)

### Icon Sizes
- **Small**: 16px
- **Medium**: 24px
- **Large**: 32px
- **XLarge**: 48px

### Common Icons
- **Success**: ✅ Checkmark
- **Warning**: ⚠️ Triangle
- **Error**: ❌ X mark
- **Info**: ℹ️ Circle i
- **Medical**: 🏥 Hospital
- **Document**: 📝 Note
- **Search**: 🔍 Magnifying glass
- **User**: 👤 Person
- **Settings**: ⚙️ Gear

---

## 6. Responsive Behavior

### Mobile (< 768px)
- Single column layout
- Stack feature cards vertically
- Collapsible navigation
- Full-width buttons
- Reduced padding (12px)
- Smaller font sizes (14px body)

### Tablet (768px - 1024px)
- 2-column grid for feature cards
- Maintain desktop layout with adjustments
- Slightly reduced padding (16px)

### Desktop (> 1024px)
- Full 3-column grid
- Maximum content width (1200px)
- Full padding (20px)
- Optimal font sizes

---

## 7. Animation & Transitions

### Timing Functions
- **Ease Out**: `cubic-bezier(0, 0, 0.2, 1)` - Entering
- **Ease In**: `cubic-bezier(0.4, 0, 1, 1)` - Exiting
- **Ease In Out**: `cubic-bezier(0.4, 0, 0.2, 1)` - Both

### Durations
- **Fast**: 150ms - Hover, focus
- **Normal**: 200ms - Transitions
- **Slow**: 300ms - Page transitions

### Common Animations
- **Fade In**: opacity 0 → 1
- **Slide Up**: translateY(20px) → 0
- **Scale**: scale(0.95) → 1
- **Hover Lift**: translateY(0) → translateY(-4px)

---

## 8. Accessibility Requirements

### Color Contrast
- **Normal Text**: Minimum 4.5:1 ratio
- **Large Text**: Minimum 3:1 ratio
- **UI Components**: Minimum 3:1 ratio

### Keyboard Navigation
- All interactive elements must be keyboard accessible
- Visible focus indicators required
- Logical tab order
- Skip navigation links

### Screen Reader Support
- Semantic HTML elements
- ARIA labels where needed
- Alt text for images
- Form labels properly associated

### Touch Targets
- Minimum size: 44x44px
- Adequate spacing between targets
- Clear visual feedback

---

## 9. Content Guidelines

### Tone & Voice
- Professional but approachable
- Clear and concise
- Avoid medical jargon in UI text
- Use active voice

### Error Messages
- Explain what went wrong
- Provide actionable next steps
- Use plain language
- Be empathetic

### Success Messages
- Confirm action completed
- Provide relevant details
- Offer next steps

### Warning Messages
- Clearly state the concern
- Explain potential consequences
- Provide options to proceed or cancel

---

## 10. Loading States

### Spinner
```css
border: 3px solid #E5E7EB
border-top-color: #2563EB
border-radius: 50%
width: 40px
height: 40px
animation: spin 1s linear infinite
```

### Skeleton Screens
- Use for content loading
- Match layout of actual content
- Subtle pulse animation
- Gray 200 background

### Progress Bars
```css
background: #E5E7EB
height: 8px
border-radius: 4px
fill: #2563EB
transition: width 0.3s
```

---

## 11. Empty States

### No Data
- Friendly illustration or icon
- Clear message explaining why empty
- Call-to-action button
- Helpful tips or suggestions

### Error State
- Error icon
- Clear error message
- Troubleshooting steps
- Contact support option

---

## 12. Modal Dialogs

### Standard Modal
```css
background: #FFFFFF
border-radius: 8px
padding: 24px
max-width: 600px
box-shadow: 0 10px 40px rgba(0,0,0,0.2)
backdrop: rgba(0,0,0,0.5)
```

### Modal Header
- Title (H3)
- Close button (top right)
- Optional subtitle

### Modal Body
- Main content
- Scrollable if needed
- Adequate padding

### Modal Footer
- Action buttons (right-aligned)
- Cancel button (left)
- Primary action (right)

---

## Implementation Notes

1. Use CSS variables for colors and spacing
2. Implement dark mode support (future)
3. Ensure all components are reusable
4. Follow BEM or similar naming convention
5. Use CSS Grid and Flexbox for layouts
6. Optimize for performance (minimize repaints)
7. Test on multiple browsers and devices
8. Validate HTML and CSS
9. Run accessibility audits
10. Document component usage

---

## Resources

- **Design Tool**: Figma (recommended)
- **Icon Library**: Heroicons, Feather Icons
- **CSS Framework**: Tailwind CSS (optional)
- **Component Library**: Custom or Headless UI
- **Testing**: Storybook for component development
