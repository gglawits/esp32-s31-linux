################################################################################
#
# tcc-riscv32
#
################################################################################

TCC_RISCV32_VERSION = de6f179e17d804541d6984bb9f3237c7ec9a6b78
TCC_RISCV32_SITE = $(call github,sellicott,tcc-riscv32,$(TCC_RISCV32_VERSION))
TCC_RISCV32_LICENSE = LGPL-2.1+
TCC_RISCV32_LICENSE_FILES = COPYING
# The musl headers come from the musl build directory.
TCC_RISCV32_DEPENDENCIES = musl

# The dynamic loader of musl for this soft-float RV32 target.
TCC_RISCV32_ELFINTERP = /lib/ld-musl-riscv32-sf.so.1

# configure takes no autoconf options.  tcc links libgcc_s.so.1 for its
# run-time helpers: the fork's libtcc1.a for RV32 has none for soft-float
# or 64-bit division, and building it would run the target tcc on the host.
define TCC_RISCV32_CONFIGURE_CMDS
	cd $(@D) && $(TARGET_CONFIGURE_OPTS) ./configure \
		--prefix=/usr \
		--cross-prefix=$(TARGET_CROSS) \
		--cc=gcc \
		--cpu=riscv32 \
		--config-musl \
		--with-libgcc \
		--elfinterp=$(TCC_RISCV32_ELFINTERP) \
		--sysincludepaths="{B}/include:{B}/sysinclude:/usr/local/include:/usr/include" \
		--extra-cflags="$(TARGET_CFLAGS)" \
		--extra-ldflags="$(TARGET_LDFLAGS)"
endef

# tccdefs_.h comes from a program that must run on the host.
define TCC_RISCV32_BUILD_CMDS
	cd $(@D) && $(HOSTCC) -DC2STR conftest.c -o c2str.exe && \
		./c2str.exe include/tccdefs.h tccdefs_.h
	$(TARGET_MAKE_ENV) $(MAKE) -C $(@D) tcc
endef

# The compiler, its own headers, the musl headers (install-headers of the
# musl build) and the C start files.  The musl headers go to
# /usr/lib/tcc/sysinclude: target-finalize removes /usr/include.
define TCC_RISCV32_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/tcc $(TARGET_DIR)/usr/bin/tcc
	mkdir -p $(TARGET_DIR)/usr/lib/tcc/include
	$(INSTALL) -m 0644 $(@D)/include/*.h $(@D)/tcclib.h \
		$(TARGET_DIR)/usr/lib/tcc/include/
	rm -rf $(TARGET_DIR)/usr/lib/tcc/sysinclude
	$(MAKE) -C $(MUSL_DIR) DESTDIR=$(TARGET_DIR)/usr/lib/tcc/sysinclude \
		includedir= install-headers
	for f in crt1.o crti.o crtn.o; do \
		$(INSTALL) -m 0644 $(STAGING_DIR)/lib/$$f $(TARGET_DIR)/usr/lib/$$f; \
	done
endef

$(eval $(generic-package))
