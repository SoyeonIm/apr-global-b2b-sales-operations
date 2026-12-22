SELECT t.product, t.tcin, t.upc, t.pack AS target_pack,
       COALESCE(n.retailer,'') AS nz_retailer,
       COALESCE(n.pack,'') AS nz_pack,
       CASE
         WHEN n.identifier IS NULL THEN 'NO_NZ_RECORD'
         WHEN t.normalized_pack='' OR n.normalized_pack='' THEN 'PACK_FIELD_GAP'
         WHEN t.normalized_pack<>n.normalized_pack THEN 'PACK_MISMATCH'
         ELSE 'MATCHED'
       END AS status
FROM target_items t
LEFT JOIN nz_items n ON t.upc=n.identifier
ORDER BY t.product;
