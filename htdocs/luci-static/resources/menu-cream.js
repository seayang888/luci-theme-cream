'use strict';
/*
 * LuCI Cream Theme - sidebar menu renderer
 * Derived from luci-theme-bootstrap menu-bootstrap.js (Apache License 2.0)
 */
'require baseclass';
'require ui';

const GROUP_ICONS = {
	status: '🍀', system: '⚙️', network: '📡', services: '🧩', nas: '💾',
	vpn: '🔒', firewall: '🛡️', statistics: '📊', docker: '🐳', modem: '📶',
	apps: '🧺', admin: '🛠️', routing: '🧭', qos: '🎚️', log: '📜'
};

const ITEM_ICONS = {
	overview: '🌤️', routes: '🧭', firewall: '🛡️', diagnostics: '🔍', realtime: '📈',
	wireless: '📶', switch: '🔀', interfaces: '🔌', network: '📡', dhcp: '🕸️',
	hosts: '💻', static: '📌', dns: '🌐', ipset: '🧷',
	system: '⚙️', admin: '🔑', software: '📦', startup: '🚀', cron: '⏰',
	mounts: '💽', led: '💡', flash: '💾', reboot: '🔄', backup: '🗂️',
	packages: '📦', opkg: '📦', language: '🈶', sshkeys: '🗝️',
	log: '📜', syslog: '📜', kernel: '🧾', systemlog: '🧾', dmesg: '🧾',
	statistics: '📊', graphs: '📈', bandwidth: '🎚️', nlbw: '🎚️',
	vpn: '🔒', openvpn: '🔐', wireguard: '🧵', zerotier: '🌌',
	docker: '🐳', containers: '📦', images: '🖼️', networks: '🕸️',
	ports: '🔢', vlan: '🎨', macs: '🏷️', mirror: '🔁', isolation: '🚧',
	eee: '🌱', lldp: '📋', qos: '🎚️', bonding: '🔗', multicast: '📮',
	uart: '🔧', fan: '🌀', poe: '⚡', reboot2: '🔄', logout: '🚪',
	tools: '🧰', terminal: '⌨️', ttyd: '⌨️', filebrowser: '🗂️'
};

function cream_icon(map, name, fallback) {
	return map[name] || fallback || '·';
}

return baseclass.extend({
	__init__() {
		ui.menu.load().then((tree) => this.render(tree));
	},

	render(tree) {
		this.renderModeMenu(tree);
		this.renderTabMenus(tree);
	},

	renderTabMenus(tree) {
		const path = L.env.dispatchpath || [];

		if (path.length < 3)
			return;

		let node = tree, url = '';

		for (let i = 0; i < 3 && node; i++) {
			node = node.children[path[i]];
			url = url + (url ? '/' : '') + path[i];
		}

		if (node)
			this.renderTabMenu(node, url);
	},

	renderTabMenu(tree, url, level) {
		const container = document.querySelector('#tabmenu');
		if (!container)
			return E([]);

		const ul = E('ul', { 'class': 'tabs' });
		const children = ui.menu.getChildren(tree);
		let activeNode = null;

		children.forEach((child) => {
			const isActive = (L.env.dispatchpath[3 + (level || 0)] == child.name);
			ul.appendChild(E('li', { 'class': 'cream-tab' + (isActive ? ' active' : '') }, [
				E('a', { 'href': L.url(url, child.name) }, [ _(child.title) ])
			]));
			if (isActive)
				activeNode = child;
		});

		if (ul.children.length == 0)
			return E([]);

		container.appendChild(ul);
		container.style.display = '';

		if (activeNode)
			this.renderTabMenu(activeNode, url + '/' + activeNode.name, (level || 0) + 1);

		return ul;
	},

	renderModeMenu(tree) {
		const ul = document.querySelector('#modemenu');
		if (!ul)
			return;

		const children = ui.menu.getChildren(tree);
		const path = L.env.dispatchpath || [];

		children.forEach((child, index) => {
			const isActive = path.length ? (child.name === path[0]) : (index === 0);

			ul.appendChild(E('li', { 'class': isActive ? 'active' : '' }, [
				E('a', { 'href': L.url(child.name) }, [ _(child.title) ])
			]));

			if (isActive)
				this.renderMainMenu(child, child.name, 0, path);
		});

		if (ul.children.length > 1)
			ul.style.display = '';
	},

	renderMainMenu(tree, url, level, path) {
		const ul = (level > 0)
			? E('ul', { 'class': (level > 1) ? 'cream-sub cream-sub2' : 'cream-sub' })
			: document.querySelector('#topmenu');

		if (!ul)
			return E([]);

		const children = ui.menu.getChildren(tree);
		const idx = level + 1;

		children.forEach((child) => {
			const childUrl = url + '/' + child.name;
			const sub = (level < 2) ? this.renderMainMenu(child, childUrl, level + 1, path) : null;
			const hasSub = !!(sub && sub.children && sub.children.length);
			const isActive = (path[idx] === child.name);

			if (!level) {
				const kids = [
					E('span', { 'class': 'ci' }, [ cream_icon(GROUP_ICONS, child.name, '·') ]),
					E('span', { 'class': 'cl' }, [ _(child.title) ])
				];

				if (hasSub)
					kids.push(E('span', { 'class': 'cx' }, [ '▾' ]));

				const head = E('a', {
					'class': 'cream-group-h',
					'href': hasSub ? '#' : L.url(url, child.name)
				}, kids);

				if (hasSub) {
					head.addEventListener('click', function(ev) {
						ev.preventDefault();
						this.parentNode.classList.toggle('open');
					});
				}

				const cls = ['cream-group'];
				if (isActive)
					cls.push('active');
				if (hasSub && isActive)
					cls.push('open');

				const parts = [ head ];
				if (hasSub)
					parts.push(sub);

				ul.appendChild(E('li', { 'class': cls.join(' ') }, parts));
			}
			else {
				const kids = [];

				if (level === 1)
					kids.push(E('span', { 'class': 'ci' }, [ cream_icon(ITEM_ICONS, child.name, '·') ]));

				kids.push(E('span', { 'class': 'cl' }, [ _(child.title) ]));

				const parts = [
					E('a', { 'href': L.url(url, child.name) }, kids)
				];

				if (hasSub)
					parts.push(sub);

				const cls = ['cream-item'];
				if (level > 1)
					cls.push('cream-item-sub');
				if (isActive)
					cls.push('active');

				ul.appendChild(E('li', { 'class': cls.join(' ') }, parts));
			}
		});

		ul.style.display = '';

		return ul;
	}
});