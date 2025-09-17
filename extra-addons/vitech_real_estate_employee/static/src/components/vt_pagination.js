/** @odoo-module **/
import {ControlPanel} from "@web/search/control_panel/control_panel";
import {VTPager} from "./vt_pager";
import {patch} from "@web/core/utils/patch";
import {KanbanController} from "@web/views/kanban/kanban_controller"
const {xml} = owl

export class VTPagination extends ControlPanel {
    setup() {
        super.setup()
    }
}
VTPagination.components={
    ...ControlPanel.components,
    VTPager
}
VTPagination.template = "vitech_real_estate_employee.VTPagination"

patch(KanbanController, {
    components: {
        ...KanbanController.components,
        VTPagination: VTPagination
    },
});
