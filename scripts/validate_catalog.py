import json
from jsonschema import Draft202012Validator
from library import ROOT, all_products

if __name__ == '__main__':
    products=all_products()
    schema=json.loads((ROOT/'catalog/schema.json').read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate({'schema_version':'0.1.0','products':[p for p,_ in products]})
    print(f'Validated {len(products)} draft products')
