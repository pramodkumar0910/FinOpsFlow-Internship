SELECT
    *
FROM {{ source('finopsflow', 'aws_billing') }}