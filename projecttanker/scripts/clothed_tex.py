# Clothed (original-outfit) variants of Rocketbox Male_Adult_06 / Female_Adult_08 (MIT) for the tanker crowd.
import sys; sys.path.insert(0, '/home/user/project/v2/scripts')
import char_textures as ct
ct.CAST['tmanc'] = dict(src='Adults/Male_Adult_06', code='m011')
ct.CAST['twomanc'] = dict(src='Adults/Female_Adult_08', code='f008')
for r in ('tmanc', 'twomanc'):
    ct.FLAT_MASK[0] = None
    ct.process(r)
