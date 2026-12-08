Native GUI app, 

For Garuda Linux.

Package Control.

Is small and lightwaight.

Update the system.

And run maintenance tasks. 

The pre installed.

Garuda Toolbox kept breaking. 

So i replaced it. 

I will post more simular apps

Like this soon !!  

------------------------------------------------------------------------------------------------------

To use package control 

Without a password prompt

Run this command in

Your terminal 

To create 

A sudoers rule:

bash

echo "$USER ALL=(ALL) NOPASSWD: /usr/bin/pacman, /usr/bin/paru, /usr/bin/garuda-health, /usr/bin/paccache, /usr/bin/journalctl" | sudo tee /etc/sudoers.d/package-control
sudo chmod 0440 /etc/sudoers.d/package-control

------------------------------------------------------------------------------------------------------

Package Control Breakdown:

🛡️ Garuda Maintenance, 

Recommended Cleaning Routine

To keep your system fast, clean

And unbreakable without wasting time

Follow these instuctions:

• 📅 Weekly: The Standard Routine (5–10 mins)

	1. Run Garuda Native Update (or Full System Update) to get the latest kernel, drivers, and AUR apps.
	2. (Tip: Avoid waiting more than 2–3 weeks between updates on a rolling-release distro to prevent keyring conflicts).
  
• ⚡ Mid-Week / In a Hurry: Quick Security Patch (1–2 mins)

	1. Run Fast Update (Official Repos) if you need a quick browser or security patch and don't have time to compile AUR packages.
  
• 🧹 Monthly: Storage & Hygiene (2 mins)

	1. Run Fast Clean (Keep 2 Versions) to reclaim gigabytes of drive space while keeping a safe local fallback for downgrades.
	2. Run Clean AUR Build Cache Only if you install a lot of large AUR packages (like custom kernels or -git apps).

• 🩺 Every Few Months (or Before Big Upgrades): Deep Maintenance

	1. Run Garuda Health Check to verify no background services have failed and your Btrfs drive has plenty of free metadata space.
	2. Run Full Clean only after you have booted into your updated system and confirmed everything works properly.

• 🚨 Emergency Only: When Updates Fail

	1. If an update throws "failed to commit transaction", "invalid or corrupted package (PGP signature)", or "unable to lock database", run Full Fix (DB Lock, Keys, Mirrors), then retry your update.

