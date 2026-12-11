library('osmextract')
library('sf')
basefp = Sys.getenv('cifs')
fff = file.path(basefp, "OSM/washington-261210.osm.pbf")
hra = st_read(file.path(basefp, 'HRA/hra_2020.shp')) |> st_transform(4326)
st_layers(fff)

bbox <- hra |> st_bbox()

# 3. Convert the bbox to a WKT polygon string
bbox <- (st_as_sfc(bbox))

res = osmextract::oe_read(
  fff,
  layer = "points", # or points, or whatever!
  extra_tags = c("addr:city", 'addr:housenumber', 'addr:postcode', 'addr:state', 'addr:street'),
  boundary = bbox
) 
library('dplyr')
a = res |> filter(!is.na(addr_housenumber))
isect = st_intersects(a, st_union(hra), sparse = FALSE)
a = a[isect[,1],]

b = st_drop_geometry(a) |> select(osm_id, addr_housenumber, addr_street, addr_city, addr_postcode)

arrow::write_parquet(b, 'osm_addresses.parquet')