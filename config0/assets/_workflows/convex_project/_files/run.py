"""Create a Convex project and its production deployment."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(wf):
    wf.required("convex_team_id", types="int", tags="tfvar,db")
    convex_project_name = wf.required("convex_project_name", types="str", tags="tfvar,db")
    wf.required("deployment_region", types="str", tags="tfvar")

    wf.add_execgroup("config0-hub:::devops-solutions::convex-project", "tf_execgroup")
    wf.add_subworkflow("config0-hub:::config0_core::tf_executor")

    wf.verify_variables()

    wf.vars.timeout = 1200
    credentials = {
        "CONVEX_ACCESS_TOKEN": shlex.quote(wf.inputvars["CONVEX_ACCESS_TOKEN"]),
    }
    tf = TFConstructor(workflow=wf, provider="convex", execgroup_name=wf.execgroups.tf_execgroup.name,
                       resource_name=convex_project_name, resource_type="convex_project", ssm_obj=credentials)
    tf.output(keys=["convex_project_id", "deployment_name", "deployment_url"])
    wf.workflows.tf_executor.insert(display=True, **tf.get())
