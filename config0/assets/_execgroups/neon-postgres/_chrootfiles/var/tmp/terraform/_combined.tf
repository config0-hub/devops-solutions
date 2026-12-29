terraform {
  required_version = ">= 1.11.0"
  required_providers {
    neon = {
      source  = "neondatabase/neon"
      version = "0.19.0-beta.5"
    }
  }
}

provider "neon" {}

variable "neon_org_id" {
  type = string
  validation {
    condition     = length(trimspace(var.neon_org_id)) > 0
    error_message = "Specify the organization that owns this project."
  }
}

variable "neon_project" { type = string }
variable "neon_region_id" { type = string }
variable "database_name" { type = string }
variable "postgres_version" { type = number }
variable "allowed_ips" {
  type    = list(string)
  default = []
}

resource "neon_project" "this" {
  org_id         = var.neon_org_id
  name           = var.neon_project
  region_id      = var.neon_region_id
  database_name  = var.database_name
  pg_version     = var.postgres_version
  allowed_ips    = length(var.allowed_ips) == 0 ? null : var.allowed_ips
  store_password = false
}

output "neon_project_id" { value = neon_project.this.id }
output "branch_id" { value = neon_project.this.branch.id }
output "database_name" { value = neon_project.this.database_name }
output "database_host" { value = neon_project.this.primary_compute.host }
