/** @odoo-module **/
import {useState} from "@odoo/owl";
import {useService} from "@web/core/utils/hooks";

export function useNotificationsSystray() {
    const ui = useState(useService("ui"));
    return {
        class: "o-vitech-NotificationSystray-class",
        get contentClass() {
            return `d-flex flex-column flex-grow-1 bg-view ${
                ui.isSmall ? "overflow-auto w-100 mh-100" : ""
            }`;
        },
        get menuClass() {
            return `p-0 o-vitech-NotificationSystray ${
                ui.isSmall
                    ? "o-vitech-systrayFullscreenDropdownMenu overflow-y-auto start-0 w-100 mh-100 d-flex flex-column mt-0 border-0 shadow-lg"
                    : ""
            }`;
        },
    };
}
