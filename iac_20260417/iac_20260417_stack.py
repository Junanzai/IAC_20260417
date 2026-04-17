import os
from aws_cdk import (
    Stack,
    aws_ec2 as ec2,
    aws_iam as iam,
    aws_s3_assets as s3_assets,
    custom_resources as cr,
    CfnOutput,
    Duration,
)
from constructs import Construct


class Iac20260417Stack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        vpc = ec2.Vpc.from_lookup(self, "DefaultVpc", is_default=True)

        sg = ec2.SecurityGroup(
            self, "InstanceSG",
            vpc=vpc,
            description="Security group for EC2 instance",
            allow_all_outbound=True,
        )
        sg.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(22), "SSH")

        role = iam.Role(
            self, "InstanceRole",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AmazonSSMManagedInstanceCore"
                )
            ],
        )

        # compress.sh をS3 Assetとしてアップロード
        script_asset = s3_assets.Asset(
            self, "CompressScript",
            path=os.path.join(os.path.dirname(__file__), "../assets/compress.sh"),
        )
        script_asset.grant_read(role)

        # UserData: S3からcompress.shを取得して配置
        user_data = ec2.UserData.for_linux()
        user_data.add_commands(
            f"aws s3 cp {script_asset.s3_object_url} /usr/local/bin/compress.sh",
            "chmod +x /usr/local/bin/compress.sh",
        )

        instance = ec2.Instance(
            self, "BaseInstance",
            instance_type=ec2.InstanceType("t3.micro"),
            machine_image=ec2.MachineImage.latest_amazon_linux2023(),
            vpc=vpc,
            security_group=sg,
            role=role,
            user_data=user_data,
            instance_name="base-instance",
        )

        # AMI作成 Custom Resource
        ami_creator = cr.AwsCustomResource(
            self, "CreateAmi",
            on_create=cr.AwsSdkCall(
                service="EC2",
                action="createImage",
                parameters={
                    "InstanceId": instance.instance_id,
                    "Name": "base-instance-ami",
                    "NoReboot": True,
                },
                physical_resource_id=cr.PhysicalResourceId.from_response("ImageId"),
            ),
            on_delete=cr.AwsSdkCall(
                service="EC2",
                action="deregisterImage",
                parameters={
                    "ImageId": cr.PhysicalResourceIdReference(),
                },
            ),
            policy=cr.AwsCustomResourcePolicy.from_statements([
                iam.PolicyStatement(
                    actions=["ec2:CreateImage", "ec2:DeregisterImage"],
                    resources=["*"],
                )
            ]),
            timeout=Duration.minutes(10),
        )
        ami_creator.node.add_dependency(instance)

        CfnOutput(self, "InstanceId", value=instance.instance_id)
        CfnOutput(self, "InstancePublicIp", value=instance.instance_public_ip)
        CfnOutput(self, "AmiId", value=ami_creator.get_response_field("ImageId"))
