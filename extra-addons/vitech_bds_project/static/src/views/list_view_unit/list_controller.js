/** @odoo-module **/
import {ListController} from "@web/views/list/list_controller";
import {registry} from "@web/core/registry";
import {listView} from "@web/views/list/list_view";
import {useService} from "@web/core/utils/hooks";
import {FilterPriceDialog} from "./filter_price_dialog";

export class UnitListController extends ListController {
    static template = 'vitech.unit.ListView'

    setup() {
        this.dialogService = useService('dialog')
        super.setup();
    }

    onFilterPriceClick = (ev) => {
        ev.stopPropagation()
        this.dialogService.add(FilterPriceDialog, {parent: this,});
    }
}

registry.category("views").add("unit_list_view", {
    ...listView,
    Controller: UnitListController,
});
