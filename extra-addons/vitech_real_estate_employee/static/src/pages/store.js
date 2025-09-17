/** @odoo-module */

const {reactive} = owl
// Define a global store
export const globalStore = reactive({
    userId: 0,
    user: null,
    setUserId(userId) {
        this.userId = userId
    },
    setUser(user) {
        this.user = user
    }
});
