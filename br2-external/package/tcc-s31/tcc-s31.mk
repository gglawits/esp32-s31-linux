################################################################################
#
# tcc-s31
#
################################################################################

# A prebuilt binary from the tcc-s31 tarball: files/ is its files/ dir.
TCC_S31_VERSION = 0.9.28rc
TCC_S31_SITE = $(TCC_S31_PKGDIR)/files
TCC_S31_SITE_METHOD = local
TCC_S31_LICENSE = LGPL-2.1+ (tcc), MIT (musl headers), GPL-2.0 with Linux-syscall-note (Linux headers)

# files/tcc reads and writes FPU CSRs, which the rv32imac core lacks.
define TCC_S31_BUILD_CMDS
	python3 -I $(TCC_S31_PKGDIR)/patch-fpu.py $(@D)/tcc $(@D)/tcc.patched
endef

# tcc looks in /usr/lib/tcc for libtcc1.ar, runmain.o and its headers,
# and for libraries there and in /usr/lib and /lib.  musl has everything
# in libc.so, so -lm, -lpthread and the others link to it.
define TCC_S31_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/tcc.patched $(TARGET_DIR)/usr/bin/tcc
	rm -rf $(TARGET_DIR)/usr/lib/tcc
	mkdir -p $(TARGET_DIR)/usr/lib/tcc
	$(INSTALL) -m 0644 $(@D)/libtcc1.ar $(@D)/runmain.o \
		$(TARGET_DIR)/usr/lib/tcc/
	cp -r $(@D)/include $(@D)/sysinclude $(TARGET_DIR)/usr/lib/tcc/
	for l in m pthread dl rt util crypt resolv xnet; do \
		ln -sf /lib/libc.so $(TARGET_DIR)/usr/lib/tcc/lib$$l.so; \
	done
	for f in crt1.o crti.o crtn.o; do \
		$(INSTALL) -m 0644 $(STAGING_DIR)/lib/$$f $(TARGET_DIR)/usr/lib/$$f; \
	done
endef

$(eval $(generic-package))
