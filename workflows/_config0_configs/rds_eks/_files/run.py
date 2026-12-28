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

def run(workflowargs):

    # instantiate authoring workflow
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 3600

    # general
    workflow.parse.add_optional(key="aws_default_region",
                                default="eu-west-1",
                                types="str")

    workflow.parse.add_required(key="env_name",
                                types="str")

    workflow.parse.add_optional(key="cloud_tags_hash",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="public_subnet_ids",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="private_subnet_ids",
                                default="null",
                                types="str")

    # rds
    workflow.parse.add_required(key="db_sg_id",
                                types="str")

    workflow.parse.add_optional(key="db_name",
                                default=None,
                                types="str")

    workflow.parse.add_optional(key="db_allocated_storage",
                                default=30,
                                types="int")

    workflow.parse.add_optional(key="db_engine",
                                default="MySQL",
                                types="str")

    workflow.parse.add_optional(key="db_engine_version",
                                default="9.7",
                                types="str")

    workflow.parse.add_optional(key="db_instance_class",
                                default="db.t3.micro",
                                types="str")

    workflow.parse.add_optional(key="db_multi_az",
                                default="false",
                                types="bool")

    workflow.parse.add_optional(key="db_storage_type",
                                default="gp2",
                                types="str")

    workflow.parse.add_optional(key="db_master_username",
                                default=None,
                                types="str")

    # publishes the ARN of the Secrets Manager secret that holds the master
    # user name and password, through aws_rds
    workflow.parse.add_optional(key="publish_to_saas",
                                default=None,
                                types="bool")

    # eks
    workflow.parse.add_required(key="vpc_id",
                                types="str")

    workflow.parse.add_optional(key="eks_cluster",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="eks_cluster_version",
                                types="str",
                                default="1.37")

    workflow.parse.add_optional(key="eks_cluster_sg_id",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="eks_node_role_arn",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="eks_node_max_capacity",
                                default=1,
                                types="int")

    workflow.parse.add_optional(key="eks_node_min_capacity",
                                default=1,
                                types="int")

    workflow.parse.add_optional(key="eks_node_desired_capacity",
                                default=1,
                                types="int")

    workflow.parse.add_optional(key="eks_node_disksize",
                                default=25,
                                types="int")

    workflow.parse.add_optional(key="eks_node_instance_types",
                                default=["t3.medium", "t3.large"],
                                types="list")

    workflow.parse.add_optional(key="eks_node_ami_type",
                                default="AL2023_x86_64_STANDARD",
                                types="str")

    # add subworkflow
    workflow.add_subworkflow("config0-hub:::aws_storage::aws_rds")
    workflow.add_subworkflow("config0-hub:::aws_eks::aws_eks")

    # initialize
    workflow.init_variables()
    workflow.init_subworkflows()

    # we can do both rds and eks in parallel
    workflow.set_parallel()

    # configure rds_name
    rds_name = f'{workflow.env_name}-rds'

    arguments = {
        "aws_default_region": workflow.aws_default_region,
        "sg_id": workflow.db_sg_id,
        "subnet_ids": workflow.private_subnet_ids,
        "allocated_storage": workflow.db_allocated_storage,
        "engine": workflow.db_engine,
        "engine_version": workflow.db_engine_version,
        "instance_class": workflow.db_instance_class,
        "storage_type": workflow.db_storage_type,
        "publicly_accessible": False,
        "storage_encrypted": True,
        "cloud_tags_hash": workflow.cloud_tags_hash,
        "rds_name": rds_name,
    }

    if workflow.db_multi_az:
        arguments["multi_az"] = workflow.db_multi_az

    if workflow.db_master_username:
        arguments["rds_master_username"] = workflow.db_master_username

    if workflow.db_name:
        arguments["db_name"] = workflow.db_name

    # None stays unset, so aws_rds keeps its own default. A False must reach
    # it too: tf_executor publishes outputs by default.
    if workflow.get_attr("publish_to_saas") is not None:
        arguments["publish_to_saas"] = workflow.get_attr("publish_to_saas")

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create rds "{rds_name}"'
    }

    workflow.aws_rds.insert(display=True,
                            **inputargs)

    # eks
    if not workflow.get_attr("eks_cluster"):
        workflow.set_variable("eks_cluster", f'{workflow.env_name}-eks')

    arguments = {
        "aws_default_region": workflow.aws_default_region,
        "vpc_id": workflow.vpc_id,
        "eks_cluster_version": workflow.eks_cluster_version,
        "eks_cluster_subnet_ids": workflow.public_subnet_ids,
        "eks_node_group_subnet_ids": workflow.private_subnet_ids,
        "eks_node_role_arn": workflow.eks_node_role_arn,
        "eks_node_max_capacity": workflow.eks_node_max_capacity,
        "eks_node_min_capacity": workflow.eks_node_min_capacity,
        "eks_node_desired_capacity": workflow.eks_node_desired_capacity,
        "eks_node_disksize": workflow.eks_node_disksize,
        "eks_node_instance_types": workflow.eks_node_instance_types,
        "eks_node_ami_type": workflow.eks_node_ami_type,
        "cloud_tags_hash": workflow.cloud_tags_hash,
        "eks_cluster": workflow.eks_cluster,
    }

    if workflow.get_attr("eks_cluster_sg_id"):
        arguments["eks_cluster_sg_id"] = workflow.eks_cluster_sg_id

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create eks cluster "{workflow.eks_cluster}"'
    }

    workflow.aws_eks.insert(display=True,
                            **inputargs)

    return workflow.get_results()
