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
    workflow.archive.run_timeout = 4200

    # Parse and validate workflow parameters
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

    workflow.parse.add_optional(key="private_route_table_id",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="private_subnet_ids",
                                default="null",
                                types="str")

    workflow.parse.add_required(key="vpc_id",
                                types="str")

    # variable set
    workflow.parse.add_optional(key="netvars_set_labels_hash",
                                default='null',
                                types="str")

    workflow.parse.add_optional(key="netvars_set_arguments_hash",
                                default='null',
                                types="str")

    workflow.parse.add_optional(key="nat_instance_types",
                                types="str",
                                default="t3.nano,t3a.nano")

    # eks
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

    # Initialize required infrastructure components
    workflow.add_subworkflow("config0-hub:::devops-solutions::network")
    workflow.add_subworkflow("config0-hub:::devops-solutions::rds_eks")

    # initialize
    workflow.init_variables()
    workflow.init_subworkflows()

    # eks
    if not workflow.get_attr("eks_cluster"):
        workflow.set_variable("eks_cluster", f'{workflow.env_name}-eks')

    # configure network
    # Set up networking infrastructure including VPC, subnets, and routing
    arguments = {
        "env_name": workflow.env_name,
        "eks_cluster": workflow.eks_cluster,
        "cloud_tags_hash": workflow.cloud_tags_hash,
        "aws_default_region": workflow.aws_default_region,
        "vars_set_labels_hash": workflow.netvars_set_labels_hash,
        "vars_set_arguments_hash": workflow.netvars_set_arguments_hash,
        "vpc_id": workflow.vpc_id,
        "public_subnet_ids": workflow.public_subnet_ids,
        "private_route_table_id": workflow.private_route_table_id,
        "nat_instance_types": workflow.nat_instance_types
    }

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create 3tier env {workflow.eks_cluster}'
    }

    workflow.network.insert(display=True, **inputargs)

    # configure rds & eks
    # Configure and deploy EKS cluster and associated resources
    arguments = {
        "aws_default_region": workflow.aws_default_region,
        "vpc_id": workflow.vpc_id,
        "env_name": workflow.env_name,
        "cloud_tags_hash": workflow.cloud_tags_hash,
        "db_sg_id": workflow.db_sg_id,
        "public_subnet_ids": workflow.public_subnet_ids,
        "private_subnet_ids": workflow.private_subnet_ids,
        "db_allocated_storage": workflow.db_allocated_storage,
        "db_engine": workflow.db_engine,
        "db_engine_version": workflow.db_engine_version,
        "db_instance_class": workflow.db_instance_class,
        "db_storage_type": workflow.db_storage_type,
        "publish_to_saas": True,
        "eks_cluster_version": workflow.eks_cluster_version,
        "eks_node_role_arn": workflow.eks_node_role_arn,
        "eks_node_max_capacity": workflow.eks_node_max_capacity,
        "eks_node_min_capacity": workflow.eks_node_min_capacity,
        "eks_node_desired_capacity": workflow.eks_node_desired_capacity,
        "eks_node_disksize": workflow.eks_node_disksize,
        "eks_node_instance_types": workflow.eks_node_instance_types,
        "eks_node_ami_type": workflow.eks_node_ami_type,
        "eks_cluster": workflow.eks_cluster
    }

    if workflow.db_multi_az:
        arguments["db_multi_az"] = workflow.db_multi_az

    if workflow.db_master_username:
        arguments["db_master_username"] = workflow.db_master_username

    if workflow.db_name:
        arguments["db_name"] = workflow.db_name

    if workflow.get_attr("eks_cluster_sg_id"):
        arguments["eks_cluster_sg_id"] = workflow.eks_cluster_sg_id

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create rds/eks cluster "{workflow.eks_cluster}"'
    }

    workflow.rds_eks.insert(display=True, **inputargs)

    return workflow.get_results()
