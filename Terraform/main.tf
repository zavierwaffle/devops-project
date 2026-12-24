terraform {
  required_version = ">= 1.0"

  required_providers {
    libvirt = {
      source  = "dmacvicar/libvirt"
      version = "~> 0.8.3"
    }
  }
}

provider "libvirt" {
  uri = "qemu:///system"
}

variable "devops_project_pool_name" {
  description = "devops-project: libvirt's pool name."
  type        = string
}

variable "devops_project_control_disk_name" {
  description = "devops-project: name of control's disk vol."
  type        = string
}

variable "devops_project_worker_disk_name" {
  description = "devops-project: name of worker's disk vol."
  type        = string
}

variable "devops_project_ssh_pub_key_path" {
  description = "devops-project: path to public SSH keys for Ansible connecting."
  type        = string
}

variable "devops_project_username" {
  description = "devops-project: determine username for VMs."
  type        = string
}

locals {
  ssh_public_key = file("${var.devops_project_ssh_pub_key_path}")
}

resource "libvirt_network" "devops_project_net" {
  name      = "devops_project_net"
  addresses = ["192.168.100.0/24"]
  bridge    = "vk3s"
  autostart = true

  dhcp {
    enabled = true
  }
}

resource "libvirt_cloudinit_disk" "devops_project_control_init" {
  name = "devops_project_control_init.iso"
  pool = "${var.devops_project_pool_name}"
  user_data = <<-EOT
    #cloud-config
    hostname: devops-project-control
    users:
      - name: ${var.devops_project_username}
        groups: [sudo, wheel]
        shell: /bin/bash
        sudo: ALL=(ALL) NOPASSWD:ALL
        ssh_authorized_keys:
          - ${local.ssh_public_key}
    package_reboot_if_required: true
    package_update: true
    package_upgrade: true
    packages:
      - openssh-server
      - python3
      - python3-apt
    runcmd:
      - apt autoremove -y
      - systemctl enable ssh
  EOT
}

resource "libvirt_cloudinit_disk" "devops_project_worker_init" {
  name = "devops_project_worker_init.iso"
  pool = "${var.devops_project_pool_name}"
  user_data = <<-EOT
    #cloud-config
    hostname: devops-project-worker
    users:
      - name: ${var.devops_project_username}
        groups: [sudo, wheel]
        shell: /bin/bash
        sudo: ALL=(ALL) NOPASSWD:ALL
        ssh_authorized_keys:
          - ${local.ssh_public_key}
    package_reboot_if_required: true
    package_update: true
    package_upgrade: true
    packages:
      - openssh-server
      - python3
      - python3-apt
    runcmd:
      - apt autoremove -y
      - systemctl enable ssh
  EOT
}

resource "libvirt_volume" "devops_project_control_disk" {
  name = "${var.devops_project_control_disk_name}"
  pool = "${var.devops_project_pool_name}"
}

resource "libvirt_volume" "devops_project_worker_disk" {
  name = "${var.devops_project_worker_disk_name}"
  pool = "${var.devops_project_pool_name}"
}

resource "libvirt_domain" "devops_project_control" {
  name   = "devops_project_control"
  memory = "2048"
  vcpu   = 2

  cloudinit = libvirt_cloudinit_disk.devops_project_control_init.id

  network_interface {
    network_id     = libvirt_network.devops_project_net.id
    wait_for_lease = true
  }

  disk {
    volume_id = libvirt_volume.devops_project_control_disk.id
  }

  console {
    type        = "pty"
    target_port = "0"
  }

  graphics {
    type        = "spice"
    listen_type = "address"
    autoport    = true
  }
}

resource "libvirt_domain" "devops_project_worker" {
  name   = "devops_project_worker"
  memory = "2048"
  vcpu   = 2

  cloudinit = libvirt_cloudinit_disk.devops_project_worker_init.id

  network_interface {
    network_id     = libvirt_network.devops_project_net.id
    wait_for_lease = true
  }

  disk {
    volume_id = libvirt_volume.devops_project_worker_disk.id
  }

  console {
    type        = "pty"
    target_port = "0"
  }

  graphics {
    type        = "spice"
    listen_type = "address"
    autoport    = true
  }
}

output "devops_project_control_ip" {
  value = libvirt_domain.devops_project_control.network_interface[0].addresses[0]
}

output "devops_project_worker_ip" {
  value = libvirt_domain.devops_project_worker.network_interface[0].addresses[0]
}
