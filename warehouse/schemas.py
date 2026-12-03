from marshmallow import Schema, fields


class ProductSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    brand = fields.Str(required=True)
    size = fields.Str(required=True)
    color = fields.Str(required=True)
    price = fields.Decimal(places=2, as_string=True, required=True)


product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
