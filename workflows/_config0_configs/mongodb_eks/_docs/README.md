# MongoDB on EC2 and Amazon EKS

`mongodb_eks` creates a MongoDB replica set and an EKS cluster in parallel.
The EKS control plane uses the public subnets. The EKS nodes and MongoDB
members use the private subnets. The regional SSM executor configures the
MongoDB hosts.

A chosen MongoDB admin login belongs in an input-variable set, not in `config0.yaml`: reference the set under this workflow's `inputvars:` and name its keys in `mongodb_username_key` and `mongodb_password_key`.

## Variables

### Required Variables

| Name | Description | Default |
|------|-------------|---------|
| env_name | Prefix for the EKS and MongoDB cluster names | &nbsp; |
| vpc_id | VPC network identifier | &nbsp; |
| ssh_key_name | EC2 key pair name for the MongoDB instances | &nbsp; |
| instance_profile_name | IAM instance profile granting SSM access | &nbsp; |
| managed_tag_key | Tag key the SSM executor matches on | &nbsp; |
| managed_tag_value | Tag value the SSM executor matches on | &nbsp; |
| install_name | Name of the `ssm_ec2_exec_eventbridge_install` record the host orders run through | &nbsp; |
| db_sg_id | Database security group ID | `null` |

### Optional Variables

| Name | Description | Default |
|------|-------------|---------|
| aws_default_region | Default AWS region | `eu-west-1` |
| cloud_tags_hash | Optional resource tags for the cloud provider. | `null` |
| public_subnet_ids | Subnet IDs required by `aws_eks_cluster` for the EKS control plane | `null` |
| private_subnet_ids | Private subnet IDs, used for the EKS node group and the MongoDB members | `null` |
| eks_cluster | EKS cluster name | `<env_name>-eks` |
| eks_cluster_version | Kubernetes version for EKS | `1.37` |
| eks_cluster_sg_id | Security group ID required when the aws_eks cluster job runs | `null` |
| eks_node_role_arn | IAM role ARN for EKS nodes | `null` |
| eks_node_max_capacity | Maximum EKS node count | `1` |
| eks_node_min_capacity | Minimum EKS node count | `1` |
| eks_node_desired_capacity | Desired EKS node count | `1` |
| eks_node_disksize | Disk size for EKS nodes (GiB) | `25` |
| eks_node_instance_types | EC2 instance types for EKS nodes | `["t3.medium", "t3.large"]` |
| eks_node_ami_type | AMI type for EKS nodes | `AL2023_x86_64_STANDARD` |
| mongodb_num_of_replicas | MongoDB replica count | `3` |
| mongodb_ami | MongoDB node AMI ID | `null` |
| mongodb_ami_filter | MongoDB AMI filter criteria | `null` |
| mongodb_ami_owner | MongoDB AMI owner ID | `null` |
| mongodb_username | MongoDB admin username | `null` |
| mongodb_password | MongoDB admin password | `null` |
| mongodb_username_key | Key of the run_definition's input-variable set that holds the admin username; replaces `mongodb_username` | `null` |
| mongodb_password_key | Key of the run_definition's input-variable set that holds the admin password; replaces `mongodb_password` | `null` |
| mongodb_instance_type | MongoDB compute instance type | `t3.micro` |
| mongodb_disksize | MongoDB node disk size (GiB) | `20` |
| mongodb_volume_size | MongoDB data volume size (GiB) | `100` |
| mongodb_cluster | MongoDB cluster name | `<env_name>-mongodb` |

## Dependencies

### Subworkflows
- [config0-hub:::mongodb::mongodb_replica_on_ec2](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/mongodb_replica_on_ec2)
- [config0-hub:::aws_eks::aws_eks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/aws_eks)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>
