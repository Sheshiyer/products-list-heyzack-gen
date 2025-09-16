# Shopify Product Import CSV Mapping Reference

## Overview
This document serves as a comprehensive reference for mapping product data to Shopify's CSV import format. It includes all standard Shopify headers, custom metafields, and additional value-added headers to streamline the import process for 127 products.

## Standard Shopify Product Headers

### Core Product Information
- **Handle** - Unique product identifier (URL-friendly)
- **Title** - Product name/title
- **Body (HTML)** - Product description in HTML format
- **Vendor** - Brand/manufacturer name
- **Product Category** - Shopify product category
- **Type** - Product type classification
- **Tags** - Comma-separated product tags
- **Published** - Publication status (TRUE/FALSE)

### Product Options & Variants
- **Option1 Name** - First variant option name (e.g., "Size", "Color")
- **Option1 Value** - First variant option value
- **Option1 Linked To** - Link to variant property
- **Option2 Name** - Second variant option name
- **Option2 Value** - Second variant option value
- **Option2 Linked To** - Link to variant property
- **Option3 Name** - Third variant option name
- **Option3 Value** - Third variant option value
- **Option3 Linked To** - Link to variant property

### Variant Details
- **Variant SKU** - Stock Keeping Unit
- **Variant Grams** - Product weight in grams
- **Variant Inventory Tracker** - Inventory tracking method
- **Variant Inventory Qty** - Available quantity
- **Variant Inventory Policy** - Inventory policy (deny/continue)
- **Variant Fulfillment Service** - Fulfillment service provider
- **Variant Price** - Product price
- **Variant Compare At Price** - Original/compare price
- **Variant Requires Shipping** - Shipping requirement (TRUE/FALSE)
- **Variant Taxable** - Tax applicability (TRUE/FALSE)
- **Variant Barcode** - Product barcode
- **Variant Image** - Variant-specific image URL
- **Variant Weight Unit** - Weight measurement unit
- **Variant Tax Code** - Tax classification code
- **Cost per item** - Product cost price

### Images
- **Image Src** - Primary product image URL
- **Image Position** - Image display order
- **Image Alt Text** - Image alternative text for accessibility

### SEO & Marketing
- **Gift Card** - Gift card status (TRUE/FALSE)
- **SEO Title** - Search engine optimized title
- **SEO Description** - Meta description for search engines

### Google Shopping Integration
- **Google Shopping / Google Product Category** - Google product category
- **Google Shopping / Gender** - Target gender
- **Google Shopping / Age Group** - Target age group
- **Google Shopping / MPN** - Manufacturer Part Number
- **Google Shopping / Condition** - Product condition (new/used/refurbished)
- **Google Shopping / Custom Product** - Custom product flag
- **Google Shopping / Custom Label 0** - Custom label 1
- **Google Shopping / Custom Label 1** - Custom label 2
- **Google Shopping / Custom Label 2** - Custom label 3
- **Google Shopping / Custom Label 3** - Custom label 4
- **Google Shopping / Custom Label 4** - Custom label 5

## Custom Metafields

### Technical Specifications
- **Communication Protocol (product.metafields.custom.communication_protocol)** - WiFi, Bluetooth, etc.
- **Power source (product.metafields.custom.power_source)** - Battery, USB-C, AC, Solar
- **Technology (product.metafields.custom.technology)** - Technical specifications
- **Inputs (product.metafields.custom.inputs)** - Input specifications

### Product Features & Content
- **FAQ's (product.metafields.custom.faq_s)** - Frequently asked questions
- **Installation (product.metafields.custom.installation)** - Installation instructions
- **Installation Type (product.metafields.custom.installation_type)** - Installation method
- **Product Type (product.metafields.custom.product_type)** - Custom product classification

### Feature Boxes (Marketing Content)
- **Product Feature Boxes 1 (product.metafields.custom.product_feature_boxes_1)**
- **Product Feature Boxes 2 (product.metafields.custom.product_feature_boxes_2)**
- **Product Feature Boxes 3 (product.metafields.custom.product_feature_boxes_3)**
- **Product Feature Boxes 4 (product.metafields.custom.product_feature_boxes_4)**
- **Product Feature Boxes 5 (product.metafields.custom.product_feature_boxes_5)**
- **Product Feature Boxes 6 (product.metafields.custom.product_feature_boxes_6)**

### Product Labels
- **Product Label 1 (product.metafields.custom.product_label_1)**
- **Product Label 2 (product.metafields.custom.product_label_2)**
- **Product Label 3 (product.metafields.custom.product_label_3)**
- **Product Label 4 (product.metafields.custom.product_label_4)**

### Showcase Content
- **Product Showcase 1 (product.metafields.custom.product_showcase_1)**
- **Product Showcase 2 (product.metafields.custom.product_showcase_2)**
- **Product Video & Thumbnail (product.metafields.custom.product_video_thumbnail)**

## Shopify Standard Metafields

### Camera & Security Products
- **Camera features (product.metafields.shopify.camera-features)**
- **Surveillance camera design (product.metafields.shopify.surveillance-camera-design)**
- **Surveillance camera mounting type (product.metafields.shopify.surveillance-camera-mounting-type)**
- **Security level (product.metafields.shopify.security-level)**

### Technical Specifications
- **Color (product.metafields.shopify.color-pattern)**
- **Connection method (product.metafields.shopify.connection-method)**
- **Connectivity technology (product.metafields.shopify.connectivity-technology)**
- **Control type (product.metafields.shopify.control-type)**
- **Material (product.metafields.shopify.material)**
- **Mounting type (product.metafields.shopify.mounting-type)**
- **Power source (product.metafields.shopify.power-source)**
- **Switch control type (product.metafields.shopify.switch-control-type)**

### Sensor Products
- **Detector operation mode (product.metafields.shopify.detector-operation-mode)**
- **Detector type (product.metafields.shopify.detector-type)**

## Product Discovery & Recommendations
- **Complementary products (product.metafields.shopify--discovery--product_recommendation.complementary_products)**
- **Related products (product.metafields.shopify--discovery--product_recommendation.related_products)**
- **Related products settings (product.metafields.shopify--discovery--product_recommendation.related_products_display)**
- **Search product boosts (product.metafields.shopify--discovery--product_search_boost.queries)**

## Google Shopping Extensions
- **Google: Custom Product (product.metafields.mm-google-shopping.custom_product)**

## Administrative Fields
- **Status** - Product status (active/draft/archived)

## Additional Value-Added Headers

### Enhanced Product Management
- **Source_Reference_Number** - Original reference from source system
- **Supplier_Information** - Supplier details and contact
- **MOQ** - Minimum Order Quantity
- **Supplier_Price** - Cost from supplier
- **Markup_Percentage** - Profit margin calculation
- **Launch_Priority** - Product launch priority (High/Medium/Low)
- **Category_Path** - Full category hierarchy
- **Seasonal_Flag** - Seasonal product indicator
- **Bundle_Eligible** - Can be bundled with other products
- **Cross_Sell_Products** - Suggested cross-sell items
- **Up_Sell_Products** - Suggested up-sell items

### Inventory & Logistics
- **Reorder_Point** - Minimum stock level for reordering
- **Lead_Time_Days** - Supplier lead time
- **Shipping_Class** - Shipping classification
- **Hazmat_Flag** - Hazardous material indicator
- **Fragile_Flag** - Fragile handling required
- **Oversized_Flag** - Oversized shipping required

### Marketing & Analytics
- **Launch_Date** - Product launch date
- **Discontinue_Date** - Product discontinuation date
- **Marketing_Campaign** - Associated marketing campaign
- **Target_Audience** - Primary target demographic
- **Competitor_Products** - Competing products
- **USP** - Unique Selling Proposition
- **Key_Benefits** - Primary product benefits
- **Pain_Points_Solved** - Customer problems addressed

### Quality & Compliance
- **Warranty_Period** - Warranty duration
- **Certification_Standards** - Compliance certifications
- **Safety_Warnings** - Important safety information
- **Age_Restrictions** - Age-related restrictions
- **Country_Restrictions** - Geographic restrictions

### Content Management
- **Content_Status** - Content completion status
- **Review_Status** - Review and approval status
- **Translation_Required** - Multi-language needs
- **Image_Count** - Number of product images
- **Video_Available** - Video content availability
- **Manual_Available** - User manual availability
- **Installation_Guide_Available** - Installation guide status

## Mapping Notes

### Current CSV Structure Analysis
The existing `product-selection.csv` contains the following key columns that need mapping:
- Product Name → Title
- Sub - Category → Product Category
- Potential Supplier → Vendor (Note: Need to remove vendor as requested)
- Heyzack Refeance Number → Variant SKU
- Price → Variant Price
- Order Price → Variant Compare At Price
- Specification → Technology metafield
- Features → Product Feature Boxes
- Communication Protocol → Communication Protocol metafield
- Power Source → Power source metafield
- Main Catagory → Type

### Special Considerations
1. **Vendor Removal**: As requested, vendor information should be excluded from the final import
2. **HTML Formatting**: Features content may need HTML formatting for Body field
3. **Image Handling**: Image URLs need to be properly formatted and accessible
4. **Metafield Formatting**: Custom metafields require proper JSON formatting
5. **SEO Optimization**: Generate SEO-friendly handles and meta descriptions

## Value-Added Headers for Enhanced Import Process

### Marketing & Conversion Optimization
- **Marketing Hero Headline** - Primary marketing message for product pages
- **Marketing Hero Subheadline** - Supporting marketing message
- **Marketing Tagline** - Memorable product tagline
- **Marketing Key Features** - Bullet-pointed key selling points
- **Marketing Customer Benefits** - Customer-focused benefit statements
- **Marketing Use Cases** - Specific use case scenarios

### Technical Documentation
- **Technical Specifications** - Detailed technical specs
- **Technical Installation Guide** - Installation instructions
- **Technical Compatibility** - Compatibility information
- **Technical Wiring Diagram** - Wiring/setup diagrams
- **Technical Protocol** - Communication protocols
- **Technical Power Source** - Power requirements

### Smart Home Integration
- **Smart Home Automations** - Automation capabilities
- **Smart Home Connected Scenes** - Scene integration options
- **Smart Home Ecosystem** - Compatible platforms (Alexa, Google, etc.)

### Business & Operations
- **Business MOQ** - Minimum order quantities
- **Business Lead Time** - Delivery timeframes
- **Business S3 URL** - Asset storage URLs
- **Business Designation FR** - French designations
- **Business Country** - Country of origin
- **Business Catalogue** - Catalog references
- **Business Packing** - Packaging information

### Enhanced SEO & Discovery
- **SEO Primary Keywords** - Main SEO keywords
- **SEO Longtail Keywords** - Long-tail keyword phrases
- **SEO URL Slug** - Custom URL slugs
- **Content Quality Score** - Internal quality rating
- **Search Boost Priority** - Search ranking priority

### Product Relationships
- **Cross Sell Products** - Products to cross-sell
- **Upsell Products** - Products to upsell
- **Bundle Compatible** - Bundle compatibility flags
- **Accessory Products** - Compatible accessories

### Inventory & Fulfillment
- **Supplier Lead Time** - Supplier delivery times
- **Seasonal Availability** - Seasonal stock patterns
- **Bulk Pricing Tiers** - Volume pricing information
- **Shipping Restrictions** - Special shipping requirements

### Customer Support
- **Installation Support Level** - Support complexity rating
- **Warranty Information** - Warranty details
- **Support Documentation URL** - Support resource links
- **Video Tutorial URL** - Tutorial video links

## Import Process Recommendations

### Pre-Import Checklist
1. **Data Validation**: Validate all required fields before import
2. **Image Preparation**: Ensure all image URLs are accessible and optimized
3. **Metafield Testing**: Test custom metafields in Shopify admin first
4. **Content Quality**: Run content robustness analysis (target >90/100)
5. **SEO Optimization**: Verify all SEO fields meet length requirements

### Import Strategy
1. **Batch Import**: Import in batches of 25-50 products for easier troubleshooting
2. **Staging Environment**: Test import in staging environment first
3. **Backup Strategy**: Always backup existing store data before bulk imports
4. **Rollback Plan**: Prepare rollback procedures for failed imports
5. **Quality Monitoring**: Monitor import success rates and content quality

### Post-Import Optimization
1. **Search Configuration**: Configure search boosts and filters
2. **Product Relationships**: Set up cross-sell and upsell relationships
3. **Collection Assignment**: Assign products to appropriate collections
4. **SEO Verification**: Verify SEO fields render correctly
5. **Performance Testing**: Test page load speeds and user experience

---

*Last Updated: [Current Date]*
*Total Products to Import: 127*
*Status: Ready for Implementation*