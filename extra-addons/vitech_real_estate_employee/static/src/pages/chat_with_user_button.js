/** @odoo-module */

import {NotificationItem} from "@mail/core/web/notification_item";

const {xml} = owl

export class ChatWithUserButton extends NotificationItem {
    setup(){
        super.setup()
    }
}

ChatWithUserButton.template = xml`
     <button class="px-5 py-3 rounded-2 fw-bold shadow-none btn-primary mb-5"
     t-on-click="()=>this.props.onClick()"
     >Start Chat</button>
`
