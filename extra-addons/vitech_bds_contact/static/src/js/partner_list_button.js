/** @odoo-module **/

import {ListController} from "@web/views/list/list_controller";
// import {ListControllerTheme} from "@vitech_real_estate_theme/views/list/list_controller_theme";
import {registry} from '@web/core/registry';
import {listView} from '@web/views/list/list_view';
// import {listViewTheme} from "@vitech_real_estate_theme/views/list/list_view_theme";
import {onWillStart, useState} from "@odoo/owl";


export class PartnerListController extends ListController {
    setup() {
        super.setup();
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
            context: {'active_ids': await this.getSelectedResIds()},
        });
    }
}

registry.category("views").add("share_contact_button", {
    ...listView,
    Controller: PartnerListController,
    buttonTemplate: "PartnerBtn.ListView.Buttons",
});