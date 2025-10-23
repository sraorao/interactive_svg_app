# Rich Text Legend Editor

## Overview

The GUI now includes a **rich text editor** for the figure legend, allowing you to:
- **Paste formatted text** directly from Word, Google Docs, or any other rich text source
- **Use a formatting toolbar** to apply styles (bold, italic, headings, lists, links)
- **Preview** the formatted text in real-time
- **Auto-convert** to clean HTML for the generated output

## Features

### ✨ Rich Text Editing
- **WYSIWYG Editor**: See formatting as you type
- **Copy-Paste Support**: Paste from Word, Google Docs, web pages, etc.
- **Formatting Toolbar**: Easy access to common formatting options
- **HTML View**: Toggle to see the underlying HTML

### 🎨 Formatting Toolbar

The toolbar includes:

| Button | Function | Shortcut |
|--------|----------|----------|
| **B** | Bold text | Cmd/Ctrl+B |
| **I** | Italic text | Cmd/Ctrl+I |
| **H1** | Heading 1 (large) | - |
| **H2** | Heading 2 (medium) | - |
| **H3** | Heading 3 (small) | - |
| **• List** | Bullet list | - |
| **🔗 Link** | Insert hyperlink | - |
| **Clear Format** | Remove all formatting | - |

### 📋 Paste from Word/Google Docs

**Simply copy and paste!** The editor automatically:
1. Preserves basic formatting (bold, italic, headings, lists)
2. Converts to clean HTML
3. Removes unnecessary styling and metadata
4. Maintains links and structure

#### Example: Pasting from Word

1. **In Word**: Select and copy your formatted text
   ```
   Figure 1: Results

   This study demonstrates significant findings:
   • Parameter A increased by 25%
   • Parameter B decreased by 15%

   See methodology for details.
   ```

2. **In App**: Click in the Legend tab, press Cmd/Ctrl+V

3. **Result**: Formatting is preserved!

## Using the Editor

### Method 1: Type and Format

1. Open the GUI: `python -m app.gui`
2. Go to the **Legend** tab
3. Type your text
4. Select text and click toolbar buttons to format
5. Click **Create Interactive HTML**

### Method 2: Paste from Word

1. In Word/Google Docs, select your formatted legend text
2. Copy (Cmd/Ctrl+C)
3. In the app, go to the **Legend** tab
4. Paste (Cmd/Ctrl+V)
5. Formatting is automatically preserved!
6. Click **Create Interactive HTML**

### Method 3: Insert Links

1. Type or select text that should be a link
2. Click the **🔗 Link** button in the toolbar
3. Enter the URL in the dialog
4. Click OK

### Method 4: View HTML Source

Want to see the HTML?
1. Click the **Show HTML** button below the editor
2. The editor switches to show raw HTML
3. Click again to return to rich text view

## What Gets Converted

### ✅ Supported Formatting

| From Source | Preserved As |
|-------------|--------------|
| **Bold** | `<strong>` or `<b>` |
| *Italic* | `<em>` or `<i>` |
| Heading 1 | `<h1>` |
| Heading 2 | `<h2>` |
| Heading 3 | `<h3>` |
| Bullet lists | `<ul>` with `<li>` |
| Numbered lists | `<ol>` with `<li>` |
| Hyperlinks | `<a href="">` |
| Paragraphs | `<p>` |

### ❌ Not Supported (Stripped)

These are removed during conversion for cleaner output:
- Font colors (use semantic HTML instead)
- Font sizes (uses predefined sizes for headings)
- Background colors
- Custom margins/padding
- Tables (not yet supported)
- Images (not yet supported)

## Technical Details

### HTML Cleaning Process

When you click "Create Interactive HTML", the app:

1. **Extracts HTML** from the rich text editor
2. **Cleans Qt-specific tags** (removes `<html>`, `<head>`, `<meta>`, etc.)
3. **Keeps semantic tags** (`<p>`, `<strong>`, `<em>`, `<h1-3>`, `<ul>`, `<li>`, `<a>`)
4. **Preserves important attributes** (`href` for links)
5. **Removes styling attributes** (inline styles, classes, etc.)
6. **Outputs clean HTML** to the templates

### Example Conversion

**Input** (from Word):
```
Bold text and italic text with a link
```

**Qt HTML** (internal):
```html
<!DOCTYPE HTML>
<html><head><meta charset="utf-8"/><style>...</style></head>
<body><p style="margin: 0px;">
<span style="font-weight:600;">Bold text</span> and
<span style="font-style:italic;">italic text</span> with a
<a href="https://example.com">link</a>
</p></body></html>
```

**Cleaned HTML** (output):
```html
<p><strong>Bold text</strong> and <em>italic text</em> with a <a href="https://example.com">link</a></p>
```

## Comparison: GUI vs CLI

### GUI Rich Text Editor
- ✅ Paste from Word/Google Docs
- ✅ Visual formatting toolbar
- ✅ WYSIWYG editing
- ✅ Real-time preview
- ✅ No Markdown knowledge needed

### CLI Markdown Input
- ✅ Text-based workflow
- ✅ Version control friendly
- ✅ Scriptable/automatable
- ✅ Works with existing Markdown files
- ⚠️ Requires Markdown knowledge

**Both methods produce the same HTML output!**

## Tips & Tricks

### 💡 Copy Formatting from Existing Documents

Already have a figure legend in a paper? Just copy and paste it!

### 💡 Use Headings for Structure

Organize long legends with headings:
```
H1: Figure 1: Overview
H2: Methods
H2: Results
H3: Statistical Analysis
```

### 💡 Clean Pasted Content

If pasted content has unwanted formatting:
1. Paste into the editor
2. Select all (Cmd/Ctrl+A)
3. Click **Clear Format**
4. Re-apply desired formatting using toolbar

### 💡 Keyboard Shortcuts

Standard keyboard shortcuts work:
- **Cmd/Ctrl+B**: Bold
- **Cmd/Ctrl+I**: Italic
- **Cmd/Ctrl+A**: Select all
- **Cmd/Ctrl+C**: Copy
- **Cmd/Ctrl+V**: Paste
- **Cmd/Ctrl+Z**: Undo

## Troubleshooting

### Formatting Not Appearing

**Problem**: Pasted text looks plain

**Solution**:
1. Make sure you're copying from a rich text source (not plain text)
2. Try pasting again
3. Or use the toolbar to format manually

### Too Much Formatting

**Problem**: Pasted text has excessive styling

**Solution**:
1. Select the text
2. Click **Clear Format**
3. Re-apply only the formatting you need

### Links Not Working

**Problem**: Link appears as text

**Solution**:
1. Select the link text
2. Click **🔗 Link** button
3. Enter the URL
4. Click OK

### Special Characters

**Problem**: Special characters (©, ™, etc.) not appearing

**Solution**: These should work fine. If not:
1. Make sure your source document is UTF-8 encoded
2. Try typing the character directly in the editor

## Example Workflow

### Complete Example: From Word to Interactive SVG

1. **Prepare your legend in Word**:
   ```
   Figure 2: Protein Expression Levels

   This heatmap shows relative expression levels across conditions.

   Key:
   • Red: High expression (>2-fold)
   • Yellow: Moderate expression (1-2 fold)
   • Blue: Low expression (<1-fold)

   Experimental details:
   - n=3 biological replicates
   - Error bars represent ±SEM
   - *p < 0.05, **p < 0.01

   For methods, see Smith et al. (2023).
   ```

2. **Copy from Word** (Cmd/Ctrl+C)

3. **Open Interactive SVG app**:
   ```bash
   python -m app.gui
   ```

4. **Load your files**:
   - Select SVG file
   - Select JSON links file (optional)

5. **Paste legend** in the Legend tab (Cmd/Ctrl+V)

6. **Configure options**:
   - Choose variants (Static, D3, Vue)
   - Set interaction mode
   - Enable options (persist, zoom, etc.)

7. **Create Interactive HTML**

8. **Result**: Your SVG with a professional legend that can be toggled on/off!

## Future Enhancements

Potential additions:
- Table support for complex legends
- Image insertion for scale bars or icons
- Custom color support for color-coded legends
- Export legend as separate HTML file
- Import legend from external HTML file

## Feedback

This feature is designed to make creating figure legends as easy as possible. If you have suggestions or encounter issues, please let us know!
