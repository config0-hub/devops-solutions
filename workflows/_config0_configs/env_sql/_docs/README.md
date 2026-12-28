# AWS network, RDS and EKS

`env_sql` calls `network`, then `rds_eks`. The second workflow creates a private
RDS instance and an EKS cluster in parallel. The NAT instance job needs
`vpc_id`, `public_subnet_ids` and `private_route_table_id` when it runs.

## Variables

### Required
| Name | Description | Default |
|------|-------------|---------|
| env_name | Prefix for the VPC, RDS instance and EKS cluster names | &nbsp; |
| vpc_id | VPC network identifier | &nbsp; |
| db_sg_id | Database security group ID | &nbsp; |

### Optional
| Name | Description | Default |
|------|-------------|---------|
| aws_default_region | Default AWS region | `eu-west-1` |
| cloud_tags_hash | Optional resource tags for the cloud provider. | `null` |
| public_subnet_ids | Subnet IDs required by the NAT instance job and `aws_eks_cluster` | `null` |
| private_route_table_id | Private route table ID | `null` |
| private_subnet_ids | Subnet IDs required by `aws_rds` and passed to the EKS node group | `null` |
| netvars_set_labels_hash | Labels in base64 that are inserted by the network variable set | `null` |
| netvars_set_arguments_hash | Arguments in base64 that are inserted by the network variable set | `null` |
| nat_instance_types | NAT instance compute types | `t3.nano,t3a.nano` |
| eks_cluster | EKS cluster name | `<env_name>-eks` |
| eks_cluster_version | Kubernetes version for EKS | `1.37` |
| eks_cluster_sg_id | Security group ID required when the aws_eks cluster job runs | `null` |
| eks_node_role_arn | IAM role ARN for EKS nodes | `null` |
| eks_node_max_capacity | Maximum EKS node count | `1` |
| eks_node_min_capacity | Minimum EKS node count | `1` |
| eks_node_desired_capacity | Desired EKS node count | `1` |
| eks_node_disksize | Disk size for EKS nodes (GiB) | `25` |
| eks_node_instance_types | EC2 instance types for EKS nodes | `["t3.medium","t3.large"]` |
| eks_node_ami_type | AMI type for EKS nodes | `AL2023_x86_64_STANDARD` |
| db_name | Database name passed to aws_rds. Unset, aws_rds derives it | `None` |
| db_allocated_storage | RDS storage in GiB | `30` |
| db_engine | Database engine | `MySQL` |
| db_engine_version | Database engine version | `9.7` |
| db_instance_class | RDS instance class | `db.t3.micro` |
| db_multi_az | Enable a Multi-AZ deployment | `false` |
| db_storage_type | RDS storage type | `gp2` |
| db_master_username | Database admin username | &nbsp; |

## Dependencies

### Subworkflows
- [config0-hub:::devops-solutions::network](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/network)
- [config0-hub:::devops-solutions::rds_eks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/rds_eks)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>
