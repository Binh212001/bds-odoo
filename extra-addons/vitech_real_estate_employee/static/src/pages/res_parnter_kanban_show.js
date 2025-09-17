/** @odoo-module */

import {registry} from "@web/core/registry"
import {useService} from "@web/core/utils/hooks"
import {globalStore} from "./store";
import {EstatesCard} from "../components/estates_card";
import {NotificationItem} from "@mail/core/web/notification_item";
import {ChatWithUserButton} from "./chat_with_user_button";
const {onWillStart, Component, useState} = owl

class ResPartnerKanbanShow extends Component {
    setup() {
        this.state = useState({
            purchased: [],
            estateList: [],
            channelId: 0
        })
        this.mailStore = useState(useService("mail.store"));
        this.threadService = useState(useService("mail.thread"));
        this.orm = useService("orm")
        this.action = useService("action")
        this.store = useState(globalStore);
        this.rpc = useService("rpc");
        onWillStart(async () => {
            try {
                const userId = localStorage.getItem("userId")
                if (!userId) {
                    throw new Error("User ID is not available");
                }
                const user = await this.orm.searchRead("res.users", [["id", "=", userId]], ['image_128', 'name', 'email', 'partner_id'])
                if (user.length === 0) {
                    throw new Error(`User with ID ${userId} not found`);
                }

                const partnerId = user[0].partner_id[0];
                const channel = await this.orm.call('discuss.channel', 'channel_get', [[partnerId]]);
                this.state.channelId = channel.id
                const res = await this.rpc("/show_estate/" + userId)
                this.store.setUser(user[0])
                this.state.purchased = res.purchased
                this.state.estateList = res.estateList
            } catch (error) {
                alert(error)
            }
        })
    }

    get threads() {
        return this.getThreads();
    }

    getThreads() {
        return this.mailStore.menuThreads;
    }

    openDiscussion(thread) {
        this.threadService.open(thread, undefined, {openMessagingMenuOnClose: true});
    }

    async onClickThread(isMarkAsRead, thread) {
        this.openDiscussion(thread);
    }

    showMyProject() {
        const userId = parseInt(localStorage.getItem("userId"), 10);
        this.action.doAction({
                name: `Đã lock bởi ${this.store?.user?.name}`,
                type: "ir.actions.act_window",
                res_model: 'vitech.real.estate.locking',
                views: [[false, "tree"], [false, "form"]],
                target: "current",
                domain: [["create_uid", "=", userId]],
                context: {'view_id': 'action_real_estate_unit_employee', 'hide_control_panel': true}
            }, {
                clearBreadcrumbs: true
            }
        )
    }

    showProjectSold() {
        const userId = parseInt(localStorage.getItem("userId"), 10);
        this.action.doAction({
                name: `Hóa đơn ${this.store?.user?.name}`,
                type: "ir.actions.act_window",
                res_model: 'vitech.real.estate.invoice',
                views: [[false, "tree"], [false, "form"]],
                target: "current",
                domain: [["create_uid", "=", userId], ['state', '=', 'approved']],
            },
            {
                clearBreadcrumbs: true,
            }
        )
    }
}

ResPartnerKanbanShow.components = {
    EstatesCard: EstatesCard,
    NotificationItem: NotificationItem,
    ChatWithUserButton: ChatWithUserButton
}
ResPartnerKanbanShow.template = "vitech_real_estate_employee.res_parnter_kanban_show"
registry.category("actions").add("vitech_real_estate_employee.res_parnter_kanban_show_action", ResPartnerKanbanShow)
