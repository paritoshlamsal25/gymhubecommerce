# Admin Dashboard Styling Guide

## Color-Coded Elements for Better UX

The admin dashboard has been updated with distinct color schemes to differentiate between model titles and data, making navigation more intuitive.

### 🎨 Color Scheme

#### 1. **App Labels (Main Sections)**
- **Colors**: Purple gradient (667eea → 764ba2)
- **Examples**: ACCOUNTS, STORE, CATEGORY, ORDERS, CARTS
- **Accent**: Yellow-orange left border (#ffc107)
- **Purpose**: Identifies major app sections

#### 2. **Model Titles**
- **Colors**: Blue gradient (4facfe → 00f2fe)
- **Examples**: "Accounts", "User profiles", "Orders", "Cart items", "Categories"
- **Accent**: Blue left border (#007bff)
- **Purpose**: Identifies individual models within each app

#### 3. **Table Headers (Column Names)**
- **Colors**: Green gradient (56ab2f → a8e063)
- **Text**: White
- **Purpose**: Identifies data column types (ID, Name, Status, etc.)

#### 4. **Data Rows**
- **Colors**: White background (#ffffff)
- **Alternate Rows**: Light gray (#f8f9fa)
- **Hover**: Slight gray highlight
- **Purpose**: Displays actual data entries

#### 5. **Action Buttons**
- **Add**: Green (#28a745) - For adding new entries
- **Change**: Blue (#007bff) - For editing entries
- **Delete**: Red (when applicable)
- **Hover**: Darker shade with subtle lift effect

### 📊 Visual Hierarchy

```
┌─────────────────────────────────────────┐
│ APP LABEL (Purple Gradient)             │ ← Top Level
├─────────────────────────────────────────┤
│ Model Title (Blue Gradient)             │ ← Second Level
├─────────────────────────────────────────┤
│ Column Headers (Green Gradient)         │ ← Third Level
├─────────────────────────────────────────┤
│ Data Row 1 (White)                      │ ← Data
│ Data Row 2 (Light Gray)                 │ ← Data
│ Data Row 3 (White)                      │ ← Data
└─────────────────────────────────────────┘
```

### 🎯 Key Improvements

1. **Clear Hierarchy**: Color gradients create visual separation between organizational levels
2. **Easy Scanning**: Alternating row colors improve readability
3. **Intuitive Navigation**: Consistent color scheme across all admin pages
4. **Professional Look**: Modern gradients and smooth transitions
5. **Accessibility**: High contrast between text and backgrounds

### 🔧 Implementation

All styles are defined in: `/static/css/admin-dashboard.css`

The CSS is automatically loaded via Jazzmin settings in `settings.py`:
```python
JAZZMIN_SETTINGS = {
    ...
    "custom_css": "css/admin-dashboard.css",
    ...
}
```

### 🚀 Usage

Simply refresh your admin dashboard after running:
```bash
python manage.py collectstatic --noinput
```

The new color scheme will be automatically applied to all admin pages.
