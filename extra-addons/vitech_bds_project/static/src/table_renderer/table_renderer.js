/** @odoo-module */

import {useBus, useService} from "@web/core/utils/hooks";
import {EventBus} from "@odoo/owl";
import {OdooConvert} from "@vitech_real_estate_core/utils/odoo_date";

const {Component, useState, onWillStart} = owl

export class TableRenderer extends Component {
    constructor() {
        super(...arguments);
    }

    setup() {
        this.bus = new EventBus();
        useBus(this.env.bus, 'call-child-method-table', this.doSomething);
        this.state = useState({
            data: {
                project_id: "",
                project_name: "",
                date: "",
                approved_count: "",
                pending_count: "",
                rejected_count: ""
            },
            dataList: [],
        })
        this.orm = useService("orm")
        this.model = "vitech.real.estate.deposit.statistics"
        onWillStart(async () => {
            await this.getAllData()
        })
    }

    async getAllData() {
        this.state.dataList = await this.orm.searchRead(this.model, [], ["project_id", "project_name", "date", "approved_count", "pending_count", "rejected_count"], {limit: 10})
    }

    async getAllDataSearch(dateRange) {
        this.state.dataList = await this.orm.searchRead(this.model,
            [
                ['date', '>=', OdooConvert.convertToOdooDateFormat(dateRange.detail.fromDate)],
                ['date', '<=', OdooConvert.convertToOdooDateFormat(dateRange.detail.toDate)]
            ],
            ["project_id", "project_name", "date", "approved_count", "pending_count", "rejected_count"], {limit: 10})
    }

    doSomething(data) {
        this.getAllDataSearch(data)
    }
}

TableRenderer.template = "vitech.TableRenderer"
