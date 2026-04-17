import aws_cdk as core
import aws_cdk.assertions as assertions

from iac_20260417.iac_20260417_stack import Iac20260417Stack

# example tests. To run these tests, uncomment this file along with the example
# resource in iac_20260417/iac_20260417_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = Iac20260417Stack(app, "iac-20260417")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
