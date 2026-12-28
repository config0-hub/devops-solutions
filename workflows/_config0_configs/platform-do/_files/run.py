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


def run(workflowargs):
    '''
    This is platform versioning example
    for the starting out guide
    '''

    # instantiate authoring workflow
    workflow = newWorkflow(workflowargs)

    # important to classify this workflow
    # as a platform workflow/configuration
    workflow.set_platform()

    billing_tag = "eval-config0-2024"

    general_labels = {
        "environment": "dev",
        "purpose": "eval-config0"
    }

    # cloud_tags arguments are passed
    # as b64 string as cloud_tags_hash
    cloud_tags = {
        "name": "cloud_tags",
        "values": {
            "cloud_tags_hash": workflow.serialize({
                **general_labels,
                "billing": billing_tag
            }, json=False)
        }
    }

    # labels for resources that are added
    general = {
        "name": "general",
        "values": general_labels
    }

    do_cloud = {
        "name": "do_cloud",
        "values": {
            "provider": "digitalocean",
            "cloudprovider": "digitalocean"
        }
    }

    # digital ocean
    workflow.add_subworkflow("config0-hub:::do::jenkins_on_do",
                             arguments=[cloud_tags],
                             labels=[
                                 general,
                                 do_cloud
                             ])

    workflow.add_subworkflow("config0-hub:::do::doks",
                             arguments=[cloud_tags],
                             labels=[
                                 general,
                                 do_cloud
                             ])

    workflow.init_subworkflows()

    return workflow.get_results()
