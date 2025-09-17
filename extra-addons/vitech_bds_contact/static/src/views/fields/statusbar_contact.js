/** @odoo-module **/
import {statusBarField, StatusBarField} from "@web/views/fields/statusbar/statusbar_field";
import {registry} from "@web/core/registry";
import {_t} from "@web/core/l10n/translation";

export class StatusBarSelectionContactField extends StatusBarField {
    static template = 'vitech.StatusBarContactField'
    strategy = {
        new: () => true,
        meet: ({currentValue}) => !(currentValue === 'new'),
        demand: ({value}) => ['new', 'meet', 'prepare'].includes(value),
        prepare: ({value}) => ['new', 'meet', 'demand'].includes(value),
        purchased: () => true
    }

    setup() {
        super.setup();
    }

    getAllItems() {
        const {foldField, name, record} = this.props;
        const currentValue = record.data[name];
        if (this.field.type === "many2one") {
            // Many2one
            return this.specialData.data.map((option) => ({
                value: option.id,
                label: option.display_name,
                isFolded: option[foldField],
                isSelected: Boolean(currentValue && option.id === currentValue[0]),
            }));
        } else {
            // Selection
            let {selection} = this.field;
            const {visibleSelection} = this.props;
            if (visibleSelection?.length) {
                selection = selection.filter(
                    ([value]) => value === currentValue || visibleSelection.includes(value)
                );
            }
            const result = selection.map(([value, label]) => ({
                value,
                label,
                isFolded: false,
                isDisable: this._checkIsDisable(currentValue, value),
                isSelected: value === currentValue,
            }));
            return result
        }
    }

    _checkIsDisable(currentValue, value) {

        return this.strategy[value]({currentValue, value})
    }
}

export const statusBarContactField = {
    ...statusBarField,
    component: StatusBarSelectionContactField,
    supportedTypes: ["selection"],
}
registry.category("fields").add("statusbar_contact", statusBarContactField);
