/** @odoo-module */

import {registry} from "@web/core/registry"
import {kanbanView} from "@web/views/kanban/kanban_view"
import {KanbanController} from "@web/views/kanban/kanban_controller"
import {useService} from "@web/core/utils/hooks"
import {globalStore} from "./store";
import {ResPartnerKanbanPanel} from "./res_partner_kanban_panel";

const SHOW_EMPLOYEE_ACTION = "vitech_real_estate_employee.res_parnter_kanban_show_action"
const {useState} = owl

class ResPartnerKanbanController extends KanbanController {
    setup() {
        super.setup()
        this.action = useService("action")
        this.router = useService('router')
        this.store = useState(globalStore)
    }

    openRecord(record) {
        localStorage.setItem("userId", record.data.id)
        this.action.doAction(SHOW_EMPLOYEE_ACTION);
    }
}
ResPartnerKanbanController.template = "vitech_real_estate_employee.KanbanViewController"


export const resPartnerKanbanView = {
    ...kanbanView,
    Controller: ResPartnerKanbanController,
}
registry.category("views").add("res_partner_kanban_view", resPartnerKanbanView)
