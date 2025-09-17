/** @odoo-module */

import {useBus, useService} from '@web/core/utils/hooks';
import {OdooConvert} from "@vitech_real_estate_core/utils/odoo_date";

const {Component, useState, onWillStart} = owl

export class TableUnitProjectBranchGeneralRenderer extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.companyService = useService("company");
        useBus(this.env.bus, 'call-child-method-table-sale_branch', this.getDataByDateRange);
        this.state = useState({
            data: {
                user_id: "",
                total_contacts: "",
                new_contacts: "",
                not_finalized_contacts: "",
                finalized_contacts: ""
            },
            dataList: [],
            // isEdit: false,
            // activeId: false,
            is_price: this.props.is_price,
            currency_symbol: "",
            current_company: this.companyService.activeCompanyIds,
        })
        this.orm = useService("orm")
        this.action = useService("action")
        this.model = "partner.dashboard"
        //this.searchInput = useRef("search-input")
        onWillStart(async () => {
            await this.getAllData()
        })
    }

    getDataByDateRange(data) {
        this.getAllDataSearch(data)
    }

    async getAllDataSearch(paramInput) {
        let params = {
            company: this.state.current_company,
            fromDate: OdooConvert.convertToOdooDateFormat(paramInput.detail.fromDate),
            toDate: OdooConvert.convertToOdooDateFormat(paramInput.detail.toDate),
        }
        let data = await this.rpc('/vitech_bds_contact/get_top_unit_project_branch_search', params);
        this.state.dataList = data['data']
        if (this.props.is_price) {
            this.state.currency_symbol = data['currency_symbol']
        }
    }

    async getAllData() {
        let param = {
            company: this.state.current_company
        }
        //this.state.dataList = await this.orm.searchRead(this.model,[],["user_id", "total_contacts", "new_contacts","not_finalized_contacts","finalized_contacts"])
        let data = await this.rpc('/vitech_bds_contact/get_top_unit_project_branch', param);
        this.state.dataList = data['data']
        if (this.props.is_price) {
            this.state.currency_symbol = data['currency_symbol']
        }
        // this.state.dataList = await this.env.services.rpc({
        //         model: 'partner.dashboard',
        //         method: 'get_top_contact',
        //         args: [],
        //     });
    }
}

TableUnitProjectBranchGeneralRenderer.template = "vitech.TableUnitProjectBranchGeneralRenderer"
