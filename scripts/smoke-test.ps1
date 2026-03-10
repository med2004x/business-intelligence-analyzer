$single = Invoke-RestMethod -Method Post -Uri "http://localhost:8086/analyze" -ContentType "application/json" -Body '{"business_unit":"north-america-enterprise","quarter":"2025-Q4","revenue":5200000,"gross_margin":0.31,"retention_rate":0.93,"growth_rate":0.19,"operating_expense_ratio":0.18}'
$batch = Invoke-RestMethod -Method Post -Uri "http://localhost:8086/analyze/batch" -ContentType "application/json" -Body '{"units":[{"business_unit":"north-america-enterprise","quarter":"2025-Q4","revenue":5200000,"gross_margin":0.31,"retention_rate":0.93,"growth_rate":0.19,"operating_expense_ratio":0.18},{"business_unit":"emea-midmarket","quarter":"2025-Q4","revenue":1800000,"gross_margin":0.18,"retention_rate":0.79,"growth_rate":0.07,"operating_expense_ratio":0.27}]}'
[pscustomobject]@{
  SingleTier = $single.tier
  BatchCount = $batch.summary.total_units
} | ConvertTo-Json
