
FOCUS_MAPPING = {
    "Provider": {
        "aws": "AWS (constant value)",
        "azure": "Microsoft (constant value)",
        "description": "Name of the cloud service provider"
    },

    "BilledCost": {
        "aws": "lineItem/UnblendedCost",
        "azure": "CostInBillingCurrency (Actual dataset)",
        "description": "Cost serving as the basis for invoicing"
    },

    "EffectiveCost": {
    "aws": "lineItem/UnblendedCost (provisional; synthetic Usage-only dataset)",
    "azure": "CostInBillingCurrency (Amortized dataset; candidate)",
    "description": "Amortized cost after applicable discounts and commitment allocation"
},
    "BillingCurrency": {
        "aws": "lineItem/CurrencyCode",
        "azure": "BillingCurrencyCode",
        "description": "Currency in which the charge is billed"
    },

    "BillingPeriodStart": {
        "aws": "bill/BillingPeriodStartDate",
        "azure": "BillingPeriodStartDate",
        "description": "Inclusive start of the billing period"
    },

    "BillingPeriodEnd": {
        "aws": "bill/BillingPeriodEndDate",
        "azure": "BillingPeriodEndDate",
        "description": "Exclusive end of the billing period"
    },

    "ChargePeriodStart": {
        "aws": "lineItem/UsageStartDate",
        "azure": "Date",
        "description": "Start of the charge period; Azure source provides date-level granularity"
    },

    "ServiceName": {
        "aws": "product/ProductName",
        "azure": "ProductName",
        "description": "Name of the cloud service or product"
    },

    "ServiceCategory": {
        "aws": None,
        "azure": None,
       "description": "AWS uses a documented ProductCode mapping; Azure uses a ResourceId lookup from the supplied FOCUS reference dataset"
    },

    "Publisher": {
        "aws": None,
        "azure": "PublisherName (618 missing values in Actual dataset)",
        "description": "Entity that makes the product or service available"
    },

    "ChargeCategory": {
        "aws": "lineItem/LineItemType (Usage only in our synthetic dataset)",
        "azure": "ChargeType (Usage, Purchase, UnusedSavingsPlan mapped to Usage)",
        "description": "FOCUS classification of the nature of a charge"
    },

    "ResourceId": {
        "aws": None,
        "azure": "ResourceId",
        "description": "Identifier of the billed resource"
    },

    "RegionId": {
        "aws": "product/region",
        "azure": "ResourceLocation",
        "description": "Provider region identifier; Azure All Regions requires special handling"
    },
    "PricingQuantity": {
    "aws": "lineItem/UsageAmount",
    "azure": "Quantity",
    "description": "Quantity of usage associated with the charge"
},
"PricingUnit": {
    "aws": None,
    "azure": "UnitOfMeasure",
    "description": "Unit of measurement for the pricing quantity"
},
"BillingAccountName": {
    "aws": None,
    "azure": "BillingAccountName",
    "description": "Name of the billing account"
},
    "ChargeDescription": {
        "aws": "lineItem/UsageType (candidate)",
        "azure": "ProductName (candidate)",
        "description": "Description of the charge; candidate source fields require validation"
    },

    "ChargePeriodEnd": {
        "aws": "lineItem/UsageEndDate",
        "azure": "Date + 1 day (date-level granularity)",
        "description": "Exclusive end of the charge period"
    },
    "ContractedCost": {
        "aws": None,
        "azure": None,
        "description": "Contracted cost is unavailable in the current source mappings"
    },

    "ListCost": {
        "aws": None,
        "azure": None,
        "description": "List price cost is unavailable in the current source mappings"
    },

    "InvoiceIssuer": {
        "aws": None,
        "azure": None,
        "description": "Invoice issuer information is unavailable in the current source mappings"
    },

    "ChargeClass": {
        "aws": None,
        "azure": None,
        "description": "Charge classification cannot be reliably determined from the current source mappings"
    }
}



CHARGE_CATEGORY_MAPPING = {
    "aws": {
        "Usage": "Usage"
    },
    "azure": {
        "Usage": "Usage",
        "Purchase": "Purchase",
        "UnusedSavingsPlan": "Usage"
    }
}

SERVICE_CATEGORY_MAPPING = {
    "aws": {
        "AmazonEC2": "Compute",
        "AmazonEBS": "Storage",
        "AmazonS3": "Storage",
        "AmazonRDS": "Databases",
        "AWSLambda": "Compute"
    },

    "azure": {
        "Storage": "Storage",
        "Microsoft Defender for Cloud": "Security",
        "Bandwidth": "Networking",
        "Virtual Network": "Networking",
        "Load Balancer": "Networking",
        "Virtual Machines": "Compute",
        "Azure Data Factory v2": "Analytics",
        "Azure App Service": "Web",
        "SQL Database": "Databases",
        "Azure Synapse Analytics": "Analytics",
        "Azure DNS": "Networking",
        "SQL Managed Instance": "Databases",
        "Insight and Analytics": "Management and Governance",
        "Event Grid": "Integration",
        "Azure Database for MySQL": "Databases",
        "Azure Kubernetes Service": "Compute",
        "Backup": "Storage",
        "Key Vault": "Security",
        "Log Analytics": "Management and Governance",
        "Functions": "Compute",
        "Container Registry": "Storage",
        "Microsoft Fabric": "Analytics",
        "Application Gateway": "Networking",
        "Container Instances": "Compute",
        "VPN Gateway": "Networking",
        "Service Bus": "Integration",
        "Logic Apps": "Integration",
        "Virtual Machines Licenses": "Compute",
        "Azure Cognitive Search": "Analytics",
        "ExpressRoute": "Networking",
        "App Configuration": "Management and Governance",
        "API Management": "Integration",
        "Azure Monitor": "Management and Governance",
        "Azure Load Testing": "Developer Tools",
        "Unassigned": "Compute"
    }
}