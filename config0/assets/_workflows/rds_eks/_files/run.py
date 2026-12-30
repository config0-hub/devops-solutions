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
    wf.run_timeout = 3600

    # general
    aws_default_region = wf.optional("aws_default_region", default="eu-west-1", types="str")
    env_name = wf.required("env_name", types="str")
    cloud_tags_hash = wf.optional("cloud_tags_hash", default="null", types="str")
    public_subnet_ids = wf.optional("public_subnet_ids", default="null", types="str")
    private_subnet_ids = wf.optional("private_subnet_ids", default="null", types="str")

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

    # publishes the ARN of the Secrets Manager secret that holds the master
    # user name and password, through aws_rds
    wf.optional("publish_to_saas", default=None, types="bool")

    # eks
    vpc_id = wf.required("vpc_id", types="str")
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

    # add subworkflow
    wf.add_subworkflow("config0-hub:::aws_storage::aws_rds")
    wf.add_subworkflow("config0-hub:::aws_eks::aws_eks")

    # we can do both rds and eks in parallel
    wf.set_parallel()

    # configure rds_name
    rds_name = f'{env_name}-rds'

    arguments = {
        "aws_default_region": aws_default_region,
        "sg_id": db_sg_id,
        "subnet_ids": private_subnet_ids,
        "allocated_storage": db_allocated_storage,
        "engine": db_engine,
        "engine_version": db_engine_version,
        "instance_class": db_instance_class,
        "storage_type": db_storage_type,
        "publicly_accessible": False,
        "storage_encrypted": True,
        "cloud_tags_hash": cloud_tags_hash,
        "rds_name": rds_name,
    }

    if db_multi_az:
        arguments["multi_az"] = db_multi_az

    if db_master_username:
        arguments["rds_master_username"] = db_master_username

    if db_name:
        arguments["db_name"] = db_name

    # None stays unset, so aws_rds keeps its own default. A False must reach
    # it too: tf_executor publishes outputs by default.
    if wf.get_attr("publish_to_saas") is not None:
        arguments["publish_to_saas"] = wf.get_attr("publish_to_saas")

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create rds "{rds_name}"'
    }

    wf.workflows.aws_rds.insert(display=True, **inputargs)

    # eks
    if not wf.get_attr("eks_cluster"):
        wf.vars.eks_cluster = f'{env_name}-eks'

    arguments = {
        "aws_default_region": aws_default_region,
        "vpc_id": vpc_id,
        "eks_cluster_version": eks_cluster_version,
        "eks_cluster_subnet_ids": public_subnet_ids,
        "eks_node_group_subnet_ids": private_subnet_ids,
        "eks_node_role_arn": eks_node_role_arn,
        "eks_node_max_capacity": eks_node_max_capacity,
        "eks_node_min_capacity": eks_node_min_capacity,
        "eks_node_desired_capacity": eks_node_desired_capacity,
        "eks_node_disksize": eks_node_disksize,
        "eks_node_instance_types": eks_node_instance_types,
        "eks_node_ami_type": eks_node_ami_type,
        "cloud_tags_hash": cloud_tags_hash,
        "eks_cluster": wf.vars.eks_cluster,
    }

    if wf.get_attr("eks_cluster_sg_id"):
        arguments["eks_cluster_sg_id"] = eks_cluster_sg_id

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create eks cluster "{wf.vars.eks_cluster}"'
    }

    wf.workflows.aws_eks.insert(display=True, **inputargs)
