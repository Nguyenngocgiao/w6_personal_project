"""clean — (stretch) bulk terminate resources matching a tag.

WARNING — DESIGN-FOR-SAFETY
---------------------------
This is the most dangerous command in the CLI. Get the contract right:

  1. DEFAULT IS DRY-RUN. Without --apply the command MUST NOT touch resources.
     It only lists what WOULD be deleted.
  2. Even with --apply, you should consider printing a summary count first
     ("about to terminate N EC2 + M volumes — proceed?"), though for this
     starter a hard `--apply` flag is enough.
  3. Never use this with a tag you don't fully own. Reflection prompt in
     README covers the blast-radius scenario.

WHAT YOU MUST BUILD
-------------------
1. `_find_targets(tag_key, tag_val)` — return a dict like:
     {"ec2": [<instance ids in non-terminal state>],
      "volume": [<volume ids in 'available' state only>]}
   Skip terminated/shutting-down instances (already gone).
   Skip in-use volumes (can't delete while attached — would error anyway).

2. `run(args)` — call _find_targets, print the plan, then either:
     - bail with "(dry-run — pass --apply to ...)"  (default)
     - or actually terminate (when --apply)

HELPERS YOU CAN USE
-------------------
From commands._common:
  parse_kv(s) -> (k, v)

AWS APIS YOU'LL NEED
--------------------
- ec2.describe_instances() + describe_volumes() — same as list_cmd
- ec2.terminate_instances(InstanceIds=[...])
- ec2.delete_volume(VolumeId=...)  (per volume, no bulk API)

VERIFY
------
    pytest tests/test_clean.py -v
"""
import boto3

from commands._common import parse_kv


def _find_targets(tag_key, tag_val):
    """Return {"ec2": [...], "volume": [...]} matching tag in non-terminal state."""
    ec2 = boto3.client("ec2")
    
    # EC2 instances
    instances = []
    paginator = ec2.get_paginator("describe_instances")
    for page in paginator.paginate():
        for res in page.get("Reservations", []):
            for inst in res.get("Instances", []):
                state = inst["State"]["Name"]
                if state in ["shutting-down", "terminated"]:
                    continue
                
                tags = inst.get("Tags", [])
                for t in tags:
                    if t["Key"] == tag_key and t["Value"] == tag_val:
                        instances.append(inst["InstanceId"])
                        break

    # Volumes
    volumes = []
    paginator = ec2.get_paginator("describe_volumes")
    for page in paginator.paginate():
        for vol in page.get("Volumes", []):
            if vol["State"] == "in-use":
                continue
                
            tags = vol.get("Tags", [])
            for t in tags:
                if t["Key"] == tag_key and t["Value"] == tag_val:
                    volumes.append(vol["VolumeId"])
                    break
                    
    return {"ec2": instances, "volume": volumes}


def run(args):
    """Entry point.

    Args set by argparse:
        args.tag    — "key=value" string (REQUIRED)
        args.apply  — bool, must be True to actually delete (default False = dry-run)
    """
    k, v = parse_kv(args.tag)
    targets = _find_targets(k, v)
    
    ec2_list = targets["ec2"]
    vol_list = targets["volume"]
    total = len(ec2_list) + len(vol_list)
    
    if total == 0:
        print("Nothing to clean.")
        return
        
    print(f"Found {len(ec2_list)} EC2 instances and {len(vol_list)} volumes matching {args.tag}.")
    
    if not args.apply:
        print("(dry-run — pass --apply to actually terminate)")
        return
        
    ec2 = boto3.client("ec2")
    if ec2_list:
        ec2.terminate_instances(InstanceIds=ec2_list)
        print(f"Terminated {len(ec2_list)} EC2 instances.")
    
    for vol in vol_list:
        ec2.delete_volume(VolumeId=vol)
    if vol_list:
        print(f"Deleted {len(vol_list)} volumes.")
