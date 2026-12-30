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

def run(wf):
    wf.run_timeout = 4200

    # Parse and validate workflow parameters
    # general
    aws_default_region = wf.optional("aws_default_region", default="eu-west-1", types="str")
    env_name = wf.required("env_name", types="str")
    cloud_tags_hash = wf.optional("cloud_tags_hash", default="null", types="str")
    public_subnet_ids = wf.optional("public_subnet_ids", default="null", types="str")
    private_route_table_id = wf.optional("private_route_table_id", default="null", types="str")
    private_subnet_ids = wf.optional("private_subnet_ids", default="null", types="str")
    vpc_id = wf.required("vpc_id", types="str")

    # variable set
    netvars_set_labels_hash = wf.optional("netvars_set_labels_hash", default='null', types="str")
    netvars_set_arguments_hash = wf.optional("netvars_set_arguments_hash", default='null', types="str")
    nat_instance_types = wf.optional("nat_instance_types", types="str", default="t3.nano,t3a.nano")

    # eks
    wf.optional("eks_cluster", default="null", types="str")
    eks_cluster_version = wf.optional("eks_cluster_version", types="str", default="1.37")
    eks_cluster_sg_id = wf.optional("eks_cluster_sg_id", default="null", types="str")
    eks_node_role_arn = wf.optional("eks_node_role_arn", default="null", types="str")
    eks_node_max_capacity = wf.optional("eks_node_max_capacity", default=1, types="int")
    eks_node_min_capacity = wf.optional("eks_node_min_capacity", default=1, types="int")
    eks_node_desired_capacity = wf.optional("eks_node_desired_capacity", default=1, types="int")
    eks_node_disksize = wf.optional("eks_node_disksize", default=25, types="int")
    eks_node_instance_types = wf.optional("eks_node_instance_types",
                                          default=["t3.medium", "t3.large"],
                                          types="list")
    eks_node_ami_type = wf.optional("eks_node_ami_type", default="AL2023_x86_64_STANDARD", types="str")

    # rds
    db_sg_id = wf.required("db_sg_id", types="str")
    db_name = wf.optional("db_name", default=None, types="str")
    db_allocated_storage = wf.optional("db_allocated_storage", default=30, types="int")
    db_engine = wf.optional("db_engine", default="MySQL", types="str")
    db_engine_version = wf.optional("db_engine_version", default="9.7", types="str")
    db_instance_class = wf.optional("db_instance_class", default="db.t3.micro", types="str")
    db_multi_az = wf.optional("db_multi_az", default="false", types="bool")
    db_storage_type = wf.optional("db_storage_type", default="gp2", types="str")
    db_master_username = wf.optional("db_master_username", default=None, types="str")

    # Initialize required infrastructure components
    wf.add_subworkflow("config0-hub:::devops-solutions::network")
    wf.add_subworkflow("config0-hub:::devops-solutions::rds_eks")

    # eks
    if not wf.get_attr("eks_cluster"):
        wf.vars.eks_cluster = f'{env_name}-eks'

    # configure network
    # Set up networking infrastructure including VPC, subnets, and routing
    arguments = {
        "env_name": env_name,
        "eks_cluster": wf.vars.eks_cluster,
        "cloud_tags_hash": cloud_tags_hash,
        "aws_default_region": aws_default_region,
        "vars_set_labels_hash": netvars_set_labels_hash,
        "vars_set_arguments_hash": netvars_set_arguments_hash,
        "vpc_id": vpc_id,
        "public_subnet_ids": public_subnet_ids,
        "private_route_table_id": private_route_table_id,
        "nat_instance_types": nat_instance_types
    }

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create 3tier env {wf.vars.eks_cluster}'
    }

    wf.workflows.network.insert(display=True, **inputargs)

    # configure rds & eks
    # Configure and deploy EKS cluster and associated resources
    arguments = {
        "aws_default_region": aws_default_region,
        "vpc_id": vpc_id,
        "env_name": env_name,
        "cloud_tags_hash": cloud_tags_hash,
        "db_sg_id": db_sg_id,
        "public_subnet_ids": public_subnet_ids,
        "private_subnet_ids": private_subnet_ids,
        "db_allocated_storage": db_allocated_storage,
        "db_engine": db_engine,
        "db_engine_version": db_engine_version,
        "db_instance_class": db_instance_class,
        "db_storage_type": db_storage_type,
        "publish_to_saas": True,
        "eks_cluster_version": eks_cluster_version,
        "eks_node_role_arn": eks_node_role_arn,
        "eks_node_max_capacity": eks_node_max_capacity,
        "eks_node_min_capacity": eks_node_min_capacity,
        "eks_node_desired_capacity": eks_node_desired_capacity,
        "eks_node_disksize": eks_node_disksize,
        "eks_node_instance_types": eks_node_instance_types,
        "eks_node_ami_type": eks_node_ami_type,
        "eks_cluster": wf.vars.eks_cluster
    }

    if db_multi_az:
        arguments["db_multi_az"] = db_multi_az

    if db_master_username:
        arguments["db_master_username"] = db_master_username

    if db_name:
        arguments["db_name"] = db_name

    if wf.get_attr("eks_cluster_sg_id"):
        arguments["eks_cluster_sg_id"] = eks_cluster_sg_id

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create rds/eks cluster "{wf.vars.eks_cluster}"'
    }

    wf.workflows.rds_eks.insert(display=True, **inputargs)
