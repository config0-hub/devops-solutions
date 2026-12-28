"""Create managed PostgreSQL in a Neon organization."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="neon_org_id", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="neon_project", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="neon_region_id", types="str", tags="tfvar")
    workflow.parse.add_required(key="database_name", types="str", tags="tfvar,db")
    workflow.parse.add_optional(key="postgres_version", types="int", tags="tfvar,db", default=17)
    workflow.parse.add_optional(key="allowed_ips", types="list", tags="tfvar", default=[])
    workflow.add_execgroup("config0-hub:::devops-solutions::neon-postgres", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()
    workflow.verify_variables()

    workflow.set_variable("timeout", 1200)
    credentials = {
        "NEON_API_KEY": shlex.quote(workflow.inputvars["NEON_API_KEY"]),
    }
    tf = TFConstructor(workflow=workflow, provider="neon", execgroup_name=workflow.tf_execgroup.name,
                       resource_name=workflow.neon_project, resource_type="neon_project", ssm_obj=credentials)
    tf.output(keys=["neon_project_id", "branch_id", "database_name", "database_host"])
    workflow.tf_executor.insert(display=True, **tf.get())
    return workflow.get_results()
