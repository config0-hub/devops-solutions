"""Create managed PostgreSQL in a Neon organization."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(wf):
    wf.required("neon_org_id", types="str", tags="tfvar,db")
    neon_project = wf.required("neon_project", types="str", tags="tfvar,db")
    wf.required("neon_region_id", types="str", tags="tfvar")
    wf.required("database_name", types="str", tags="tfvar,db")
    wf.optional("postgres_version", types="int", tags="tfvar,db", default=17)
    wf.optional("allowed_ips", types="list", tags="tfvar", default=[])

    wf.add_execgroup("config0-hub:::devops-solutions::neon-postgres", "tf_execgroup")
    wf.add_subworkflow("config0-hub:::config0_core::tf_executor")

    wf.verify_variables()

    wf.vars.timeout = 1200
    credentials = {
        "NEON_API_KEY": shlex.quote(wf.inputvars["NEON_API_KEY"]),
    }
    tf = TFConstructor(workflow=wf, provider="neon", execgroup_name=wf.execgroups.tf_execgroup.name,
                       resource_name=neon_project, resource_type="neon_project", ssm_obj=credentials)
    tf.output(keys=["neon_project_id", "branch_id", "database_name", "database_host"])
    wf.workflows.tf_executor.insert(display=True, **tf.get())
