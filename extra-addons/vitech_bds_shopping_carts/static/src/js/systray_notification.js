/** @odoo-module **/
import {registry} from "@web/core/registry";
import {useService} from "@web/core/utils/hooks";
import {Component, useState, useRef, EventBus,useEffect} from "@odoo/owl";
import {Dropdown} from "@web/core/dropdown/dropdown";
import {hasTouch} from "@web/core/browser/feature_detection";
import {NotificationItem} from "@mail/core/web/notification_item";
import {useNotificationsSystray} from "../utils/common/hooks";

const {DateTime} = luxon;

// import {registry} from "@web/core/registry";
//
// const myService = {
//     dependencies: ['bus_service'], start(_, {bus_service}) {
//         console.log('Add notification')
//         bus_service.addChannel('my-event') // New channel
//         bus_service.addEventListener('notification', ({detail: notifications}) => {
//             console.log({notifications})
//             for (const {payload, type} ofnotifications
//         )
//             {
//                 if (type === "my-event") {
//                     this.myEventHandler(payload)
//                 }
//             }
//         });
//         bus_service.addEventListener('connect', () => {
//             console.log('Connected')
//         });
//         bus_service.start();
//     },
//     myEventHandler(event) {
//         console.log({event});
//     }
// };
// registry.category("services").add("myService", myService);

export class CartSystray extends Component {
    static components = {
        Dropdown, NotificationItem
    }

    setup() {
        this.orm = useService("orm");
        this.user = useService("user");
        this.dropdownRef = useRef(null)
        this.busService = this.env.services.bus_service
        this.channel = "vitech_cart"
        this.busService.addChannel(this.channel)
        this.busService.addEventListener("notification", this.onMessage.bind(this))
        this.root = document.getElementById('o-vitech-NotificationSystray');
        this.notificationSystray = useNotificationsSystray();
        this.hasTouch = hasTouch;
        this.installPrompt = useState(useService("installPrompt"));
        this.action = useService("action");
        this.ui = useState(useService("ui"));
        this.state = useState({
            activeTab: 'all',
            isOpen: false,
            loading: false,
            is_select_all: false,
            counter_loading: 10,
            counter_loading_today: 10,
            counter_loading_unread: 10,
            total_price: (0).toLocaleString(undefined,),
            currency_symbol:'',
            notificationData: []
        })
        this._initIdForData();
        // useEffect(() => {
        //     const dropdownMenu = this.dropdownRef.current;
        //     dropdownMenu?.addEventListener("scroll", onScroll);
        //     dropdownMenu?.addEventListener("touchmove", onScroll);
        //
        //     return () => {
        //         dropdownMenu?.removeEventListener("scroll", onScroll);
        //         dropdownMenu?.removeEventListener("touchmove", onScroll);
        //     };
        // }, []);
        document.addEventListener("scroll", (event) => {
        });
    }



    onMessage({detail: notifications}) {
        this._initIdForData()
        // notifications = notifications.filter(item => item.payload.channel === this.channel)
        //   notifications.forEach(item => {
        //       console.log(item)
        //       // this.state.data.push(item.payload.data)
        //   })
    }

    async _initIdForData() {
        const data = await this.orm.searchRead(
            'vitech.real.estate.cart.list', [["user_id", "=", this.user.userId], ['is_hide', '=', false]], ['id', 'cart_id', 'unit_id', 'unit_name', 'unit_code', 'is_select', 'price', 'currency_id', 'state', 'icon_src', 'is_muted', 'is_read', 'is_hide', 'user_id', 'create_date', 'currency_symbol']);
        const dataConvert = data.map(item => {
            return {
                ...item,
                'price_item': item.price.toLocaleString(undefined,),
                'create_date': DateTime.fromFormat(item.create_date, "yyyy-MM-dd HH:mm:ss", {zone: 'utc'}),
            }
        })
        this.state.notificationData = dataConvert.sort((a, b) => b.create_date - a.create_date)
        this.setTotalPrice()
    }

    setTotalPrice(){
        var total = 0
        if (this.state.notificationData.length > 0) {
            total = this.state.notificationData.filter(element => element.is_select).reduce((total, item) => total + item.price, 0);
            var currency_symbols = this.state.notificationData.map(item => item.currency_symbol)
            this.state.currency_symbol = currency_symbols[0]
        }
        this.state.total_price = total.toLocaleString(undefined,)
    }

    onScroll() {
        const scrollPosition = window.innerHeight + window.scrollY;
        const pageHeight = document.documentElement.scrollHeight;
        if (scrollPosition >= pageHeight - 50 && !this.state.loading) {
            this.loadMoreData();
        }
    }

    async loadMoreData() {
        this.state.loading = true;
        await new Promise(resolve => setTimeout(resolve, 1000));
        if (this.state.activeTab == 'all') {
            this.state.counter_loading_today += 3
            this.state.counter_loading += 3;
            this.beforeTodayNotification;
        } else {
            if (this.state.activeTab == 'unread') {
                this.state.counter_loading_unread += 3
                this.unreadNotifications;
            }
        }
        this.state.loading = false;
    }

    beforeOpen() {
    }

    onClickNavTab(tabId) {
        if (this.state.activeTab === tabId) {
            return;
        }
        this.state.activeTab = tabId;
    }

    get tabs() {
        return [
            {
                icon: "fa fa-list",
                id: "all",
                label: "Tất cả"
            },
            {
                icon: "fa fa-envelope-o",
                id: "unread",
                label: "Chưa đọc",
            },
        ];
    }

    get counter() {
        return this.state.notificationData.length;
    }

    get allNotifications() {
        return this.state.notificationData.sort((a, b) => b.create_date - a.create_date);
    }

    get todayNotification() {
        const counter1 = this.state.notificationData.filter(element => element.create_date.toISODate() == DateTime.local().toISODate()).length;
        return this.state.notificationData.filter(element => element.create_date.toISODate() == DateTime.local().toISODate()).slice(0, this.state.counter_loading_today);
    }

    get beforeTodayNotification() {
        const counter1 = this.state.notificationData.filter(element => element.create_date.toISODate() < DateTime.local().toISODate()).length;
        return this.state.notificationData.filter(element => element.create_date.toISODate() < DateTime.local().toISODate()).slice(0, this.state.counter_loading);
    }

    get unreadNotifications() {
        const counter1 = this.state.notificationData.filter(notification => !notification.is_read).length;
        return this.state.notificationData.filter(notification => !notification.is_read).slice(0, this.state.counter_loading_unread);
    }

    get hasNotification() {
        return this.state.notificationData.length > 0;
    }

    set setHideNotification(notification) {
        notification.is_hide = 1;
    }

    async onClickThread(item) {
        if (!item.is_read) {
            item.is_muted = item.is_muted + 1
            item.is_read = 1
            await this.orm.write('vitech.real.estate.cart.list', [item.id], {
                is_muted: item.is_muted,
                is_read: item.is_read,
            });
        }
        const action = await this.orm.call('vitech.real.estate.cart.list', 'get_form_view_action', [item.id, item.unit_id]);
        if (action) {
            this.state.isOpen = false
            this.action.doAction(action);
        }
        this._initIdForData()
    }

    async onClickMarkAsRead(item) {
        if (!item.is_muted) {
            item.is_muted = item.is_muted + 1
            item.is_read = 1
            await this.orm.write('vitech.real.estate.cart.list', [item.id], {
                is_muted: item.is_muted,
                is_read: item.is_read,
            });
            this._initIdForData()
        }
        const action = await this.orm.call('vitech.real.estate.cart.list', 'get_form_view_action', [item.id, item.unit_id[0]]);
        if (action) {
            this.state.isOpen = false
            this.action.doAction(action);
        }
        this.close()
    }

    async onClickHide(item) {
        event.stopPropagation();
        if (!item.is_hide) {
            item.is_hide = 1
            await this.orm.unlink('vitech.real.estate.cart.list', [item.id]);
        }
        this._initIdForData()
    }

    async onClickSelectItem(item) {
        event.stopPropagation();
        item.is_select = !item.is_select
        await this.orm.write('vitech.real.estate.cart.list', [item.id], {
            is_select: item.is_select,
        });
        this._initIdForData()
        this.state.is_select_all = this.is_selected_all
    }

    is_selected_all() {
        for (let record in this.state.notificationData) {
            if (record.is_select == false) {
                return false
            }
        }
        return true
    }

    async onClickSelectAll(is_select_all) {
        this.state.is_select_all = is_select_all
        if (this.is_selected_all) {
            var data = this.state.notificationData.map(item => item.unit_id)
            var ids = data.map(item => item[0])
            await this.orm.write('vitech.real.estate.cart.list', ids, {
                is_select: this.state.is_select_all,
            });
            await this._initIdForData()
            this.state.notificationData = this.state.notificationData.map(notification => ({
                ...notification,
                is_select: is_select_all,
            }));
            this.render()
        }
    }

    async deleteAll() {
        var ids = this.state.notificationData.map(item => item.id)
        await this.orm.unlink('vitech.real.estate.cart.list', ids);
        await this._initIdForData()
    }

    async deleteSelected() {
        var ids = this.state.notificationData.filter(notification => notification.is_select).map(item => item.id)
        await this.orm.unlink('vitech.real.estate.cart.list', ids);
        await this._initIdForData()
    }

    close() {
        document.body.click();
    }

}

CartSystray.template = "vitech.CartStored";
export const systrayCart = {
    Component: CartSystray,
};

registry.category("systray").add("CartSystray", systrayCart, {sequence: 28});
