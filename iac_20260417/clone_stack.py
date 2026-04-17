from aws_cdk import (
    Stack,
    aws_ec2 as ec2,
    aws_iam as iam,
    CfnOutput,
)
from constructs import Construct


class CloneStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, ami_id: str, instance_count: int = 1, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        vpc = ec2.Vpc.from_lookup(self, "DefaultVpc", is_default=True)

        sg = ec2.SecurityGroup(
            self, "CloneSG",
            vpc=vpc,
            description="Security group for cloned instances",
            allow_all_outbound=True,
        )
        sg.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(22), "SSH")

        role = iam.Role(
            self, "CloneInstanceRole",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AmazonSSMManagedInstanceCore"
                )
            ],
        )
        profile = iam.CfnInstanceProfile(
            self, "CloneInstanceProfile",
            roles=[role.role_name],
        )

        for i in range(instance_count):
            cloned = ec2.CfnInstance(
                self, f"ClonedInstance{i}",
                instance_type="t3.micro",
                image_id=ami_id,
                security_group_ids=[sg.security_group_id],
                iam_instance_profile=profile.ref,
                tags=[{"key": "Name", "value": f"cloned-instance-{i}"}],
            )
            CfnOutput(self, f"ClonedInstanceId{i}", value=cloned.ref)
            CfnOutput(self, f"ClonedInstancePublicIp{i}", value=cloned.attr_public_ip)
