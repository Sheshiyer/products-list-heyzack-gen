# Header Restructuring Guide: Precision-Based Organization with Google Apps Script

## Objective

To systematically reorganize headers by priority of precision, transitioning from specific to generic categories. This approach ensures that the most detailed and actionable headers are prioritized while maintaining logical hierarchical relationships between related header groups.

## Overview

This guide provides a comprehensive framework for restructuring spreadsheet headers using Google Apps Script, focusing on creating a precision gradient that moves from highly specific, actionable headers to more general, categorical ones.

## Implementation Plan

### Phase 1: Header Identification and Classification

#### Step 1.1: Analyze Current Header Structure
- Scan all existing headers in the spreadsheet
- Identify header patterns and naming conventions
- Categorize headers by domain (e.g., product attributes, metadata, system fields)

#### Step 1.2: Define Precision Levels
- **Level 1 (Highest Precision)**: Specific, actionable headers with direct business impact
- **Level 2 (High Precision)**: Detailed descriptive headers with clear categorization
- **Level 3 (Medium Precision)**: Functional headers with moderate specificity
- **Level 4 (Low Precision)**: General categorical headers
- **Level 5 (Lowest Precision)**: System or administrative headers

### Phase 2: Priority-Based Grouping

#### Step 2.1: Group Related Headers
- Identify semantic relationships between headers
- Create logical groupings based on business function
- Establish parent-child relationships within groups

#### Step 2.2: Apply Precision Scoring
- Assign numerical precision scores to each header
- Consider factors: specificity, business impact, actionability, uniqueness

### Phase 3: Hierarchical Restructuring

#### Step 3.1: Establish Header Hierarchy
- Organize headers within groups by decreasing specificity
- Maintain logical flow from specific to general
- Ensure related headers are positioned adjacently

#### Step 3.2: Validate Precision Gradients
- Verify that precision decreases consistently
- Check for logical gaps or inconsistencies
- Ensure business logic is preserved

## Script Templates

### 1. Header Identification and Classification Script

```javascript
/**
 * Header Classification System
 * Identifies and categorizes headers based on precision levels
 */

function classifyHeaders() {
  const sheet = SpreadsheetApp.getActiveSheet();
  const headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  
  const headerClassification = {
    level1: [], // Highest precision
    level2: [], // High precision
    level3: [], // Medium precision
    level4: [], // Low precision
    level5: []  // Lowest precision
  };
  
  headers.forEach((header, index) => {
    const precision = calculatePrecisionScore(header);
    const level = determinePrecisionLevel(precision);
    
    headerClassification[level].push({
      name: header,
      index: index,
      precision: precision,
      originalPosition: index + 1
    });
  });
  
  return headerClassification;
}

/**
 * Calculate precision score for a header
 * @param {string} header - The header text to analyze
 * @return {number} Precision score (0-100)
 */
function calculatePrecisionScore(header) {
  let score = 0;
  
  // Specificity indicators
  const specificityPatterns = [
    /metafield:/i,           // +30 points
    /\.([\w_]+)$/,          // +25 points for dot notation
    /specific|exact|precise/i, // +20 points
    /\b(id|sku|code|number)\b/i, // +15 points
    /\b(type|category|class)\b/i, // +10 points
    /\b(description|details)\b/i  // +5 points
  ];
  
  // Business impact indicators
  const impactPatterns = [
    /price|cost|revenue/i,   // +25 points
    /inventory|stock/i,      // +20 points
    /customer|user/i,        // +15 points
    /product|item/i,         // +10 points
    /brand|vendor/i          // +8 points
  ];
  
  // Apply specificity scoring
  specificityPatterns.forEach(pattern => {
    if (pattern.test(header)) {
      score += getPatternScore(pattern);
    }
  });
  
  // Apply business impact scoring
  impactPatterns.forEach(pattern => {
    if (pattern.test(header)) {
      score += getPatternScore(pattern);
    }
  });
  
  // Length and complexity bonus
  if (header.length > 20) score += 5;
  if (header.includes('_') || header.includes('.')) score += 3;
  
  return Math.min(score, 100); // Cap at 100
}

/**
 * Determine precision level based on score
 * @param {number} score - Precision score
 * @return {string} Precision level
 */
function determinePrecisionLevel(score) {
  if (score >= 80) return 'level1';
  if (score >= 60) return 'level2';
  if (score >= 40) return 'level3';
  if (score >= 20) return 'level4';
  return 'level5';
}
```

### 2. Priority-Based Sorting Algorithm

```javascript
/**
 * Priority-Based Header Sorting
 * Sorts headers within groups by precision and business logic
 */

function sortHeadersByPriority(headerGroups) {
  const sortedGroups = {};
  
  Object.keys(headerGroups).forEach(level => {
    sortedGroups[level] = headerGroups[level].sort((a, b) => {
      // Primary sort: Precision score (descending)
      if (b.precision !== a.precision) {
        return b.precision - a.precision;
      }
      
      // Secondary sort: Business priority
      const aPriority = getBusinessPriority(a.name);
      const bPriority = getBusinessPriority(b.name);
      
      if (bPriority !== aPriority) {
        return bPriority - aPriority;
      }
      
      // Tertiary sort: Alphabetical
      return a.name.localeCompare(b.name);
    });
  });
  
  return sortedGroups;
}

/**
 * Get business priority score for a header
 * @param {string} headerName - Header name
 * @return {number} Business priority score
 */
function getBusinessPriority(headerName) {
  const priorityMap = {
    // Core business identifiers
    'handle': 100,
    'title': 95,
    'sku': 90,
    'price': 85,
    
    // Product information
    'description': 80,
    'type': 75,
    'vendor': 70,
    'tags': 65,
    
    // Inventory management
    'inventory_quantity': 60,
    'inventory_policy': 55,
    
    // SEO and marketing
    'seo_title': 50,
    'seo_description': 45,
    
    // System fields
    'published': 40,
    'created_at': 35,
    'updated_at': 30
  };
  
  // Check for exact matches
  const lowerHeader = headerName.toLowerCase();
  if (priorityMap[lowerHeader]) {
    return priorityMap[lowerHeader];
  }
  
  // Check for partial matches
  for (const [key, value] of Object.entries(priorityMap)) {
    if (lowerHeader.includes(key)) {
      return value * 0.8; // Reduced score for partial match
    }
  }
  
  return 0; // Default priority
}
```

### 3. Gradient-Based Grouping Functions

```javascript
/**
 * Gradient-Based Header Grouping
 * Creates logical groups with smooth precision transitions
 */

function createPrecisionGradient(classifiedHeaders) {
  const gradientGroups = [];
  
  // Define group templates with precision ranges
  const groupTemplates = [
    {
      name: 'Core Identifiers',
      minPrecision: 90,
      maxPrecision: 100,
      priority: 1
    },
    {
      name: 'Product Attributes',
      minPrecision: 70,
      maxPrecision: 89,
      priority: 2
    },
    {
      name: 'Metafield Specifications',
      minPrecision: 60,
      maxPrecision: 79,
      priority: 3
    },
    {
      name: 'Business Logic',
      minPrecision: 40,
      maxPrecision: 59,
      priority: 4
    },
    {
      name: 'System Fields',
      minPrecision: 0,
      maxPrecision: 39,
      priority: 5
    }
  ];
  
  // Assign headers to gradient groups
  groupTemplates.forEach(template => {
    const groupHeaders = [];
    
    Object.values(classifiedHeaders).flat().forEach(header => {
      if (header.precision >= template.minPrecision && 
          header.precision <= template.maxPrecision) {
        groupHeaders.push(header);
      }
    });
    
    if (groupHeaders.length > 0) {
      gradientGroups.push({
        ...template,
        headers: groupHeaders.sort((a, b) => b.precision - a.precision)
      });
    }
  });
  
  return gradientGroups.sort((a, b) => a.priority - b.priority);
}

/**
 * Apply gradient-based restructuring
 * @param {Array} gradientGroups - Grouped headers with precision gradients
 */
function applyGradientRestructuring(gradientGroups) {
  const sheet = SpreadsheetApp.getActiveSheet();
  const newHeaderOrder = [];
  
  // Build new header order based on gradient groups
  gradientGroups.forEach(group => {
    group.headers.forEach(header => {
      newHeaderOrder.push({
        name: header.name,
        originalIndex: header.originalPosition,
        newIndex: newHeaderOrder.length + 1,
        group: group.name,
        precision: header.precision
      });
    });
  });
  
  // Rearrange columns based on new order
  rearrangeColumns(sheet, newHeaderOrder);
  
  return newHeaderOrder;
}

/**
 * Rearrange columns in the spreadsheet
 * @param {Sheet} sheet - The active sheet
 * @param {Array} newOrder - New column order
 */
function rearrangeColumns(sheet, newOrder) {
  const totalColumns = sheet.getLastColumn();
  const allData = sheet.getRange(1, 1, sheet.getLastRow(), totalColumns).getValues();
  
  // Create new data array with rearranged columns
  const rearrangedData = allData.map(row => {
    const newRow = new Array(newOrder.length);
    newOrder.forEach((orderItem, newIndex) => {
      newRow[newIndex] = row[orderItem.originalIndex - 1];
    });
    return newRow;
  });
  
  // Clear existing data and write rearranged data
  sheet.clear();
  if (rearrangedData.length > 0) {
    sheet.getRange(1, 1, rearrangedData.length, rearrangedData[0].length)
          .setValues(rearrangedData);
  }
}
```

## Input/Output Formats

### Expected Input Format

```
Original Headers (Example):
| Handle | Title | Description | Metafield: specs.weight | Price | Vendor | Type | Metafield: features.color | SKU | Tags | Published |
```

### Expected Output Format

```
Restructured Headers (Precision Gradient):
| Handle | SKU | Title | Price | Metafield: specs.weight | Metafield: features.color | Description | Type | Vendor | Tags | Published |

Precision Levels:
- Level 1 (90-100): Handle, SKU, Title, Price
- Level 2 (70-89): Metafield: specs.weight, Metafield: features.color
- Level 3 (50-69): Description, Type
- Level 4 (30-49): Vendor, Tags
- Level 5 (0-29): Published
```

## Validation Criteria

### 1. Precision Gradient Validation

```javascript
/**
 * Validate precision gradients are maintained
 * @param {Array} restructuredHeaders - Headers in new order
 * @return {Object} Validation results
 */
function validatePrecisionGradient(restructuredHeaders) {
  const validation = {
    isValid: true,
    violations: [],
    gradientScore: 0
  };
  
  // Check for precision decreases
  for (let i = 1; i < restructuredHeaders.length; i++) {
    const current = restructuredHeaders[i];
    const previous = restructuredHeaders[i - 1];
    
    if (current.precision > previous.precision) {
      validation.violations.push({
        position: i,
        issue: 'Precision increase detected',
        current: current.name,
        previous: previous.name,
        currentPrecision: current.precision,
        previousPrecision: previous.precision
      });
      validation.isValid = false;
    }
  }
  
  // Calculate gradient smoothness score
  validation.gradientScore = calculateGradientSmoothness(restructuredHeaders);
  
  return validation;
}

/**
 * Calculate gradient smoothness score
 * @param {Array} headers - Ordered headers
 * @return {number} Smoothness score (0-100)
 */
function calculateGradientSmoothness(headers) {
  if (headers.length < 2) return 100;
  
  let totalDifference = 0;
  let maxPossibleDifference = 0;
  
  for (let i = 1; i < headers.length; i++) {
    const difference = Math.abs(headers[i-1].precision - headers[i].precision);
    totalDifference += difference;
    maxPossibleDifference += 100; // Maximum possible difference
  }
  
  const smoothness = 100 - ((totalDifference / maxPossibleDifference) * 100);
  return Math.max(0, Math.min(100, smoothness));
}
```

### 2. Business Logic Validation

```javascript
/**
 * Validate business logic is preserved
 * @param {Array} originalHeaders - Original header order
 * @param {Array} restructuredHeaders - New header order
 * @return {Object} Business validation results
 */
function validateBusinessLogic(originalHeaders, restructuredHeaders) {
  const validation = {
    isValid: true,
    issues: [],
    recommendations: []
  };
  
  // Check for critical header positioning
  const criticalHeaders = ['handle', 'title', 'sku', 'price'];
  const criticalPositions = restructuredHeaders
    .filter(h => criticalHeaders.some(ch => h.name.toLowerCase().includes(ch)))
    .map(h => h.newIndex);
  
  // Ensure critical headers are in first 10 positions
  criticalPositions.forEach(pos => {
    if (pos > 10) {
      validation.issues.push({
        type: 'Critical header positioning',
        message: `Critical header at position ${pos} should be within first 10 columns`
      });
      validation.isValid = false;
    }
  });
  
  return validation;
}
```

## Usage Examples

### Before Restructuring
```
Headers: [ID, Description, Random_Field, Metafield: specs.weight, Title, Price, Notes, Handle, SKU]
Precision Issues:
- No logical grouping
- Critical fields scattered
- Inconsistent precision flow
```

### After Restructuring
```
Headers: [Handle, SKU, Title, Price, Metafield: specs.weight, Description, ID, Random_Field, Notes]
Precision Gradient:
- Handle (95) → SKU (90) → Title (95) → Price (85)
- Metafield: specs.weight (75)
- Description (60) → ID (45)
- Random_Field (20) → Notes (15)
```

## Implementation Checklist

- [ ] Run header classification analysis
- [ ] Apply precision scoring algorithm
- [ ] Create gradient-based groups
- [ ] Validate precision flow
- [ ] Test business logic preservation
- [ ] Execute column rearrangement
- [ ] Generate restructuring report
- [ ] Verify data integrity

## Best Practices

1. **Always backup data** before running restructuring scripts
2. **Test on sample data** first to validate logic
3. **Review precision scores** manually for edge cases
4. **Maintain audit trail** of all changes made
5. **Document custom business rules** for future reference
6. **Validate results** against business requirements
7. **Consider user workflow impact** when restructuring

## Troubleshooting

### Common Issues
- **Precision ties**: Use secondary sorting criteria (business priority, alphabetical)
- **Missing headers**: Ensure all columns are captured in initial scan
- **Data loss**: Verify column mapping before applying changes
- **Performance**: Process large datasets in batches

### Recovery Procedures
- Keep backup of original structure
- Implement rollback functionality
- Log all transformation steps
- Provide manual override options

---

*This guide provides a comprehensive framework for systematic header restructuring using precision-based organization principles with Google Apps Script implementation.*