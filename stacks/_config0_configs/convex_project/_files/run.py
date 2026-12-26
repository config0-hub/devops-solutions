"""Create a Convex project and its production deployment."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="convex_team_id", types="int", tags="tfvar,db")
    stack.parse.add_required(key="convex_project_name", types="str", tags="tfvar,db")
    stack.parse.add_required(key="deployment_region", types="str", tags="tfvar")
    stack.add_execgroup("config0-hub:::devops-solutions::convex-project", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()
    stack.verify_variables()

    stack.set_variable("timeout", 1200)
    credentials = {
        "CONVEX_ACCESS_TOKEN": shlex.quote(stack.inputvars["CONVEX_ACCESS_TOKEN"]),
    }
    tf = TFConstructor(stack=stack, provider="convex", execgroup_name=stack.tf_execgroup.name,
                       resource_name=stack.convex_project_name, resource_type="convex_project", ssm_obj=credentials)
    tf.output(keys=["convex_project_id", "deployment_name", "deployment_url"])
    stack.tf_executor.insert(display=True, **tf.get())
    return stack.get_results()
