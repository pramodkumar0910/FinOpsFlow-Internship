SELECT
    *
FROM {{ source('finopsflow', 'azure_actual') }}