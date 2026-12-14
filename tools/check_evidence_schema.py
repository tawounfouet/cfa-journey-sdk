"""Optional schema check. Requires jsonschema in the tooling environment."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path,nargs='?',default=ROOT/'contracts/evidence-example.json');a=p.parse_args()
    schema=json.loads((ROOT/'contracts/evidence-manifest.schema.json').read_text());Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema,format_checker=FormatChecker());m=json.loads(a.manifest.read_text());validator.validate(m)
    for key,value in [('release_allowed',True),('mastery_attested',True),('artifact_sha256','bad')]:
        bad=m|{key:value}
        if validator.is_valid(bad):raise SystemExit('Invalid manifest accepted: '+key)
        print('PASS: rejected invalid '+key)
    print('PASS: schema and input manifest valid')

if __name__=='__main__':main()
