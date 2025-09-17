/** @odoo-module **/
import {Pager} from "@web/core/pager/pager";

const {useState} = owl

export class VTPager extends Pager {
    setup() {
        this.state = useState({
            currentPage: 1,
        })
    }

    async onUpdatePagination(page, limit) {
        this.state.currentPage = page
        page <= 0 ? this.update(0, limit, true) : this.update((page - 1) * limit, limit, true)
    }

    vt_navigate(direction) {
        const prev = this.state.currentPage <= 1 ? 1 : this.state.currentPage - 1
        const prevOffset = this.state.currentPage < 1 ? 0 : this.state.currentPage - 1
        const nextOffset = this.state.currentPage >= Math.floor(this.props.total / this.props.limit)
            ? Math.ceil(this.props.total / this.props.limit) : this.state.currentPage + 1
        this.state.currentPage = direction == 1 ? nextOffset : prev
        const prevOffsetCondition = prevOffset == 0 ? 0 : prevOffset - 1
        const offset = direction == 1 ? (nextOffset - 1) * this.props.limit : (prevOffsetCondition) * this.props.limit
        this.update(offset, this.props.limit, true);
    }
}

VTPager.template = "vitech_real_estate_employee.VTPager"
