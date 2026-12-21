SELECT
    *
FROM {{ source('finopsflow', 'azure_amortized') }}