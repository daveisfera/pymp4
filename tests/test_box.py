#!/usr/bin/env python
"""
   Copyright 2016 beardypig

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
"""
import logging
import unittest

from construct import Container
from pymp4.parser import Box

log = logging.getLogger(__name__)


class BoxTests(unittest.TestCase):
    def test_ftyp_parse(self):
        self.assertEqual(
            Box.parse(b'\x00\x00\x00\x18ftypiso5\x00\x00\x00\x01iso5avc1'),
            Container(offset=0)
            (type=b"ftyp")
            (major_brand=b"iso5")
            (minor_version=1)
            (compatible_brands=[b"iso5", b"avc1"])
            (end=24)
        )

    def test_ftyp_build(self):
        self.assertEqual(
            Box.build(dict(
                type=b"ftyp",
                major_brand=b"iso5",
                minor_version=1,
                compatible_brands=[b"iso5", b"avc1"])),
            b'\x00\x00\x00\x18ftypiso5\x00\x00\x00\x01iso5avc1')

    def test_mdhd_parse(self):
        self.assertEqual(
            Box.parse(
                b'\x00\x00\x00\x20mdhd\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0fB@\x00\x00\x00\x00U\xc4\x00\x00'),
            Container(offset=0)
            (type=b"mdhd")(version=0)(flags=0)
            (creation_time=0)
            (modification_time=0)
            (timescale=1000000)
            (duration=0)
            (language="und")
            (end=32)
        )

    def test_mdhd_build(self):
        mdhd_data = Box.build(dict(
            type=b"mdhd",
            creation_time=0,
            modification_time=0,
            timescale=1000000,
            duration=0,
            language=u"und"))
        self.assertEqual(len(mdhd_data), 32)
        self.assertEqual(mdhd_data,
                         b'\x00\x00\x00\x20mdhd\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0fB@\x00\x00\x00\x00U\xc4\x00\x00')

        mdhd_data64 = Box.build(dict(
            type=b"mdhd",
            version=1,
            creation_time=0,
            modification_time=0,
            timescale=1000000,
            duration=0,
            language=u"und"))
        self.assertEqual(len(mdhd_data64), 44)
        self.assertEqual(mdhd_data64,
                         b'\x00\x00\x00,mdhd\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0fB@\x00\x00\x00\x00\x00\x00\x00\x00U\xc4\x00\x00')

    def test_moov_build(self):
        moov = \
            Container(type=b"moov")(children=[  # 96 bytes
                Container(type=b"mvex")(children=[  # 88 bytes
                    Container(type=b"mehd")(version=0)(flags=0)(fragment_duration=0),  # 16 bytes
                    Container(type=b"trex")(track_ID=1),  # 32 bytes
                    Container(type=b"trex")(track_ID=2),  # 32 bytes
                ])
            ])

        moov_data = Box.build(moov)

        self.assertEqual(len(moov_data), 96)
        self.assertEqual(
            moov_data,
            b'\x00\x00\x00\x60moov'
            b'\x00\x00\x00\x58mvex'
            b'\x00\x00\x00\x10mehd\x00\x00\x00\x00\x00\x00\x00\x00'
            b'\x00\x00\x00\x20trex\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
            b'\x00\x00\x00\x20trex\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
        )

    def test_smhd_parse(self):
        in_bytes = b'\x00\x00\x00\x10smhd\x00\x00\x00\x00\x00\x00\x00\x00'
        self.assertEqual(
            Box.parse(in_bytes + b'padding'),
            Container(offset=0)
            (type=b"smhd")(version=0)(flags=0)
            (balance=0)(reserved=0)(end=len(in_bytes))
        )

    def test_smhd_build(self):
        smhd_data = Box.build(dict(
            type=b"smhd",
            balance=0))
        self.assertEqual(len(smhd_data), 16),
        self.assertEqual(smhd_data, b'\x00\x00\x00\x10smhd\x00\x00\x00\x00\x00\x00\x00\x00')

    def test_elst_v0_parse(self):
        in_bytes = bytes.fromhex(
            '00000028656c7374'                    # size=40, 'elst'
            '00000000'                            # version+flags
            '00000002'                            # entry_count=2
            '000000e0' 'ffffffff' '00010000'      # entry[0]: dur=224, media_time=-1, rate=1
            '00000000' '00000000' '00010000'      # entry[1]: dur=0, media_time=0, rate=1
        )
        self.assertEqual(
            Box.parse(in_bytes),
            Container(offset=0)
            (type=b"elst")(version=0)(flags=0)
            (entries=[
                Container(segment_duration=224)(media_time=-1)(media_rate_integer=1)(media_rate_fraction=0),
                Container(segment_duration=0)(media_time=0)(media_rate_integer=1)(media_rate_fraction=0),
            ])
            (end=len(in_bytes))
        )

    def test_elst_v0_build(self):
        elst_data = Box.build(dict(
            type=b"elst",
            entries=[dict(segment_duration=1000, media_time=100)]))
        self.assertEqual(len(elst_data), 28)
        self.assertEqual(
            elst_data,
            b'\x00\x00\x00\x1celst\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x03\xe8\x00\x00\x00\x64\x00\x01\x00\x00')

    def test_elst_v1_parse(self):
        in_bytes = (b'\x00\x00\x00$elst\x01\x00\x00\x00\x00\x00\x00\x01'
                    b'\x00\x00\x00\x00\x00\x00\x03\xe8'
                    b'\x00\x00\x00\x00\x00\x00\x00\x64'
                    b'\x00\x01\x00\x00')
        self.assertEqual(
            Box.parse(in_bytes),
            Container(offset=0)
            (type=b"elst")(version=1)(flags=0)
            (entries=[Container(segment_duration=1000)(media_time=100)(media_rate_integer=1)(media_rate_fraction=0)])
            (end=len(in_bytes))
        )

    def test_stbl_esds_parse(self):
        esds_content = bytes.fromhex(
            '00000000'                          # version + flags
            '03' '80808022'                     # ES_Descriptor tag=3, size=34
            '0001' '00'                         # ES_ID=1, flags=0
            '04' '80808014'                     # DecoderConfig tag=4, size=20
            '40' '15'                           # object_type_indication, stream_type
            '000000'                            # buffer_size_db=0
            '0000442e' '0000442e'               # max_bitrate=17454, avg_bitrate=17454
            '05' '80808002' '0634'              # DecoderSpecificInfo tag=5, size=2, DecConfig=1588
            '06' '80808001' '02'                # SLConfig tag=6, size=1, predefined=2
        )
        esds_box = (8 + len(esds_content)).to_bytes(4, 'big') + b'esds' + esds_content
        stbl_box = (8 + len(esds_box)).to_bytes(4, 'big') + b'stbl' + esds_box

        parsed = Box.parse(stbl_box)
        self.assertEqual(parsed.type, b"stbl")
        self.assertEqual(len(parsed.children), 1)

        esds = parsed.children[0]
        self.assertEqual(esds.type, b"esds")
        self.assertEqual(esds.end - esds.offset, 51)
        self.assertEqual(esds.version, 0)
        self.assertEqual(esds.flags, 0)

        es = esds.es_descriptor
        self.assertEqual(es.tag, 0x03)
        self.assertEqual(es.size, 34)
        self.assertEqual(es.es_id, 1)

        dc = es.decoder_config
        self.assertEqual(dc.tag, 0x04)
        self.assertEqual(dc.size, 20)
        self.assertEqual(dc.buffer_size_db, 0)
        self.assertEqual(dc.max_bitrate, 17454)
        self.assertEqual(dc.avg_bitrate, 17454)

        dsi = dc.decoder_specific_info
        self.assertEqual(dsi.tag, 0x05)
        self.assertEqual(dsi.size, 2)
        self.assertEqual(dsi.data, bytes.fromhex('0634'))  # 1588

        sl = es.sl_config
        self.assertEqual(sl.tag, 0x06)
        self.assertEqual(sl.size, 1)
        self.assertEqual(sl.predefined, 2)

    def test_udta_parse(self):
        meta_bytes = bytes.fromhex(
            '000000596d657461' '00000000'                     # meta size=89, ver+flags
            '0000002168646c72' '00000000'                     # hdlr size=33, ver+flags
            '00000000' '6d646972' '6170706c' '0000000000000000' '00'  # pre_def, 'mdir', 'appl'+reserved, name=""
            '0000002c696c7374'                                # ilst size=44
            '00000024a9746f6f'                                # '©too' size=36
            '0000001c64617461'                                # data size=28
            '00000001' '00000000'                             # type_indicator=UTF-8, locale=0
            '4c61766636322e332e313030'                        # "Lavf62.3.100"
        )
        in_bytes = (8 + len(meta_bytes)).to_bytes(4, 'big') + b'udta' + meta_bytes

        parsed = Box.parse(in_bytes)
        self.assertEqual(parsed.type, b"udta")
        self.assertEqual(parsed.end, 97)

        meta = parsed.children[0]
        self.assertEqual(meta.type, b"meta")
        self.assertEqual(meta.version, 0)

        hdlr, ilst = meta.children
        self.assertEqual(hdlr.type, b"hdlr")
        self.assertEqual(hdlr.handler_type, b"mdir")

        self.assertEqual(ilst.type, b"ilst")
        self.assertEqual(len(ilst.entries), 1)

        too = ilst.entries[0]
        self.assertEqual(too.type, b"\xa9too")
        self.assertEqual(len(too.children), 1)

        data = too.children[0]
        self.assertEqual(data.type, b"data")
        self.assertEqual(data.type_indicator, 1)
        self.assertEqual(data.locale, 0)
        self.assertEqual(data.value, b"Lavf62.3.100")

    def test_stsd_parse(self):
        tx3g_data = b'\x00\x00\x00\x00\x01\xFF\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x00\x12\xFF\xFF\xFF\xFF\x00\x00\x00\x12ftab\x00\x01\x00\x01\x05Serif'
        in_bytes = b'\x00\x00\x00\x50stsd\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00\x40tx3g\x00\x00\x00\x00\x00\x00\x00\x01' + tx3g_data
        self.assertEqual(
            Box.parse(in_bytes + b'padding'),
            Container(offset=0)
            (type=b"stsd")(version=0)(flags=0)
            (entries=[Container(format=b'tx3g')(data_reference_index=1)(data=tx3g_data)])
            (end=len(in_bytes))
        )

    def test_stsd_hvc1_parse(self):
        in_bytes = bytes.fromhex(
            '000000ff73747364' '00000000' '00000001'     # stsd size+type, ver+flags, entry count
            '000000ef' '68766331' '000000000000' '0001'  # entry size, 'hvc1', padding, dri
            '00000000000000000000000000000000'           # VisualSampleEntry pre_defined/reserved
            '050002d0' '00480000' '00480000' '00000000'  # width=1280, height=720, resolutions, reserved
            '0001'                                       # frame_count
            '00000000000000000000000000000000'
            '00000000000000000000000000000000'           # compressorname (32 bytes)
            '0018' 'ffff'                                # depth, pre_defined
            '00000085' '68766343'                        # hvcC size + type
            '0101600000000000000000005af000fcfdf8f800001303a0'
            '0001002340010c01ffff01600000030000030000030000030096bc0c0000030004000003007940a1'
            '0001002d42010101600000030000030000030000030096a00280802d1636f924c8cbf9df21670080000003008000000f04a2'
            '000100074401e076b02640'                     # end of hvcC raw bytes
            '00000014' '62747274' '00000000' '01028000' '01027fc8'  # btrt box
        )
        parsed = Box.parse(in_bytes)
        self.assertEqual(parsed.type, b"stsd")
        self.assertEqual(parsed.end, 255)
        self.assertEqual(len(parsed.entries), 1)

        entry = parsed.entries[0]
        self.assertEqual(entry.format, b"hvc1")
        self.assertEqual(entry.data_reference_index, 1)
        self.assertEqual(entry.width, 1280)
        self.assertEqual(entry.height, 720)
        self.assertEqual(entry.horizontal_resolution, 72)
        self.assertEqual(entry.vertical_resolution, 72)
        self.assertEqual(entry.frame_count, 1)
        self.assertEqual(entry.depth, 24)
        self.assertEqual(entry.color_table_id, -1)

        hvcC = entry.avc_data
        self.assertEqual(hvcC.type, b"hvcC")
        self.assertEqual(hvcC.version, 1)
        self.assertEqual(hvcC.general_profile, 1)
        self.assertEqual(hvcC.general_level, 90)
        self.assertEqual(hvcC.chroma_format, 1)
        self.assertEqual(hvcC.num_temporal_layers, 2)
        self.assertEqual(hvcC.nalu_length_size, 3)

        self.assertEqual(len(entry.sample_info), 1)
        btrt = entry.sample_info[0]
        self.assertEqual(btrt.type, b"btrt")
        self.assertEqual(btrt.maxBitrate, 16941056)
        self.assertEqual(btrt.avgBirate, 16941000)
