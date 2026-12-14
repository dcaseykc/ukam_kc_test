from uk_address_matcher import (
    AddressMatcher,
    ExactMatchStage,
    UniqueTrigramStage,
    SplinkStage,
    prepare_canonical_folder
)
import duckdb as ddb
import time
import logging

logging.basicConfig(
    filename='debug_wsl.log',
    filemode='w',  # Use 'a' to append, 'w' to overwrite each run
    encoding='utf-8',
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Init duckdb
con = ddb.connect()

# DL the "canonical" list of addresses
canonical = ddb.query("select * from 'https://github.com/dcaseykc/ukam_kc_test/raw/refs/heads/main/canonical_addresses.parquet'")
# DL the list of addresses (pulled from OSM)
findme = ddb.query(
    """
    select osm_id as unique_id,
    concat(addr_housenumber, ' ', addr_street, ', ', addr_city, ' ', addr_postcode) as address_concat, 
    addr_postcode as postcode
    from 'https://github.com/dcaseykc/ukam_kc_test/raw/refs/heads/main/osm_addresses.parquet'
    limit 5000
    """)

start = time.perf_counter()
mtch = AddressMatcher(
    canonical_addresses=canonical,
    addresses_to_match=findme,
    con=con,
    stages = [
        ExactMatchStage(),
        UniqueTrigramStage(),
        SplinkStage(
            final_match_weight_threshold = 10.0,
            final_distinguishability_threshold = 1.0
        )
    ]
)

res = mtch.match()
end = time.perf_counter()