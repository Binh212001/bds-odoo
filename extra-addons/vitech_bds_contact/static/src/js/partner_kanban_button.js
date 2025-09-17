/** @odoo-module **/

import {KanbanController} from "@web/views/kanban/kanban_controller";
import {registry} from '@web/core/registry';
import { kanbanView } from "@web/views/kanban/kanban_view";
import { useService } from "@web/core/utils/hooks";
import {onWillStart, useState} from "@odoo/owl";

export class PartnerKanbanController extends KanbanController {
    setup() {
        super.setup();
        this.rpc = useService("rpc");
        this.state = useState({
            canShareContacts: false
        });
        onWillStart(async () => {
            this.state.canShareContacts = await this.canShareContacts()

        });
    }


    async canShareContacts() {
        const response = await this.rpc('/vitech_bds_contact/show_share_contact_btn');
        return response.is_show
    }

    async OpenShareContactsWizard() {
        this.actionService.doAction({
            type: 'ir.actions.act_window',
            res_model: 'share.customer.wizard',
            name: 'Chuyển khách cho giám đốc Sale',
            view_mode: 'form',
            view_type: 'form',
            views: [[false, 'form']],
            target: 'new',
            res_id: false,
            view_id: 'view_share_customer_wizard_form',
            // context: {'active_ids': await this.getSelectedResIds()},
        });
    }
}

registry.category("views").add("share_contact_kanban_button", {
    ...kanbanView,
    Controller: PartnerKanbanController,
    buttonTemplate: "PartnerBtn.ListView.Buttons",
});