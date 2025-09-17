/** @odoo-module */

import {useBus, useService} from '@web/core/utils/hooks';
import {OdooConvert} from "@vitech_real_estate_core/utils/odoo_date";

const {Component, useState, onWillStart} = owl

export class TableRendererSale extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.companyService = useService("company");
        // this.companySelector = useState(this.env.companySelector);
        // console.log(this.companyService.activeCompanyIds)
        // console.log(this.companyService.currentCompany.id)
        useBus(this.env.bus, 'call-child-method-table', this.getDataByDateRange);
        this.state = useState({
            data: {
                user_id: "",
                total_contacts: "",
                new_contacts: "",
                not_finalized_contacts: "",
                finalized_contacts: ""
            },
            dataList: [],
            is_price: this.props.is_price,
            currency_symbol: "",
            current_company: this.companyService.currentCompany,
        })
        this.orm = useService("orm")
        this.action = useService("action")
        this.model = "partner.dashboard"
        onWillStart(async () => {
            await this.getAllData()
        })
    }

    getDataByDateRange(data) {
        this.getAllDataSearch(data)
    }

    async getAllDataSearch(param_input) {
        let params = {
            company: this.state.current_company,
            fromDate: OdooConvert.convertToOdooDateFormat(param_input.detail.fromDate),
            toDate: OdooConvert.convertToOdooDateFormat(param_input.detail.toDate),
        }
        let data = await this.rpc('/vitech_bds_contact/get_top_project_sale_search', params);
        this.state.dataList = data['data']
        if (this.props.is_price) {
            this.state.currency_symbol = data['currency_symbol']
        }
    }

    async getAllData() {
        let params = {
            company: this.state.current_company
        }
        // this.state.dataList = await this.orm.searchRead(this.model,[],["user_id", "total_contacts", "new_contacts","not_finalized_contacts","finalized_contacts"])
        let data = await this.rpc('/vitech_bds_contact/get_top_project_sale', params);
        this.state.dataList = data['data']
        if (this.props.is_price) {
            this.state.currency_symbol = data['currency_symbol']
        }
    }
}

TableRendererSale.template = "vitech.TableRendererSale"
