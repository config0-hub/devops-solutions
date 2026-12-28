# DigitalOcean platform catalogue

`platform-do` registers `jenkins_on_do` and `doks` as child workflows. Select a
child with `workflow_alias` in `config0.yaml`. The platform supplies `cloud_tags_hash`
and the `general` and `do_cloud` labels. Registering the catalogue does not
launch either child.

## Variables

This platform declares no arguments.

## Dependencies

### Subworkflows
- [config0-hub:::do::jenkins_on_do](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/jenkins_on_do)
- [config0-hub:::do::doks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/doks)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
</pre>
