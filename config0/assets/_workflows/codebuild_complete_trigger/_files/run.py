"""
# Copyright (C) 2025 Gary Leong <gary@config0.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from config0_publisher.terraform import TFConstructor


def run(wf):
    """Route CodeBuild completion events through SNS to a Lambda function."""

    topic_name = wf.required("topic_name", tags="tfvar", types="str")
    wf.required("lambda_name", tags="tfvar", types="str")
    wf.optional("initiator", tags="tfvar", types="str")
    aws_default_region = wf.optional("aws_default_region",
                                     default="us-east-1",
                                     tags="tfvar,resource,db,tf_exec_env",
                                     types="str")

    wf.add_execgroup(
        "config0-hub:::aws::codebuild_evntbrdg_sns_lambda", "tf_execgroup"
    )
    wf.add_subworkflow('config0-hub:::config0_core::tf_executor')

    tf = TFConstructor(workflow=wf,
                       provider="aws",
                       execgroup_name=wf.execgroups.tf_execgroup.name,
                       resource_name=topic_name,
                       resource_type="sns_topic_subscription")

    tf.include(values={
        "aws_default_region": aws_default_region,
        "topic_name": topic_name,
    })

    tf.output(keys=["sns_topic_arn", "cloudwatch_arn", "endpoint"])

    wf.workflows.tf_executor.insert(display=True, **tf.get())
