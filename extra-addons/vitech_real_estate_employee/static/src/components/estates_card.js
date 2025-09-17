/** @odoo-module */
import {useService} from "@web/core/utils/hooks";

const {Component} = owl

export class EstatesCard extends Component {
    setup() {
        this.action = useService('action')
        this.orm = useService('orm')
    }

    async openProject(project) {
        this.action.doAction(
            {
                'name': "Dự án",
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'views': [[false, 'form']],
                'res_model': 'vitech.real.estate.unit',
                'res_id': project.id,
                'target': 'current',
            }, {
                clearBreadcrumbs: true,
            }
        );
    }
}

EstatesCard.props = {
    estate: Object
}

EstatesCard.template = "vitech_real_estate_employee.EstatesCard"
