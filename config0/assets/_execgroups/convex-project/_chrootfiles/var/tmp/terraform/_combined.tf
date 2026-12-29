terraform {
  required_version = ">= 1.11.0"
  required_providers {
    convex = {
      source  = "registry.terraform.io/srs/convex"
      version = "0.2.0"
    }
  }
}

provider "convex" {}

variable "convex_team_id" {
  type = number
  validation {
    condition     = var.convex_team_id > 0 && floor(var.convex_team_id) == var.convex_team_id
    error_message = "Use the team's numeric Convex ID."
  }
}

variable "convex_project_name" { type = string }
variable "deployment_region" { type = string }

resource "convex_project" "this" {
  name    = var.convex_project_name
  team_id = var.convex_team_id
}

resource "convex_deployment" "prod" {
  project_id                  = convex_project.this.id
  deployment_type             = "prod"
  region                      = var.deployment_region
  is_default                  = true
  send_logs_to_client         = false
  dashboard_edit_confirmation = true
}

output "convex_project_id" { value = convex_project.this.id }
output "deployment_name" { value = convex_deployment.prod.name }
output "deployment_url" { value = convex_deployment.prod.deployment_url }
