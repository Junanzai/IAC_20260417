#!/usr/bin/env python3
import os
import aws_cdk as cdk

from iac_20260417.iac_20260417_stack import Iac20260417Stack
from iac_20260417.clone_stack import CloneStack

account = os.environ.get("CDK_DEFAULT_ACCOUNT") or os.environ.get("AWS_ACCOUNT_ID")
env_tokyo = cdk.Environment(account=account, region="ap-northeast-1")

app = cdk.App()

# base-instanceの作成とAMI生成
Iac20260417Stack(app, "Iac20260417Stack", env=env_tokyo)

# 既存AMIから複製（ami_idとinstance_countを変えるだけで増減可能）
ami_id = os.environ.get("BASE_AMI_ID", "")
CloneStack(app, "CloneStack",
    ami_id=ami_id,
    instance_count=1,
    env=env_tokyo,
)

app.synth()
