SELECT u.product AS us_product, u.pack AS us_pack, u.retailer_code AS tcin,
       u.identifier AS gtin, u.source AS us_source,
       n.product AS nz_product, n.pack AS nz_pack, n.retailer AS nz_retailer,
       n.retailer_code AS nz_retailer_code, n.identifier_type AS nz_identifier_type,
       n.display_availability AS nz_availability, n.source AS nz_source,
       n.source_age AS nz_source_age,
       u.normalized_pack AS us_normalized_pack, n.normalized_pack AS nz_normalized_pack,
       CASE WHEN u.normalized_pack<>'' AND n.normalized_pack<>'' AND u.normalized_pack=n.normalized_pack
            THEN '규격 일치' ELSE '식별번호 대사' END AS pack_match,
       CASE WHEN u.identifier_type='UPC' AND n.identifier_type='UPC'
            THEN 'UPC 일치' ELSE '상품 식별번호 일치' END AS match_type
FROM retailer_master u
JOIN retailer_master n ON u.identifier=n.identifier
WHERE u.market='US' AND n.market='New Zealand'
ORDER BY u.product;
