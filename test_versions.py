import pytest
from astropy.io import fits
from fits_schema.exceptions import RequiredMissing, WrongType, WrongValue

from ogadf_schema.common_headers import URL
from ogadf_schema.events import EVENTS, GTI
from ogadf_schema.irfs import BKG_3D


@pytest.fixture
def events():
    hdu = fits.BinTableHDU.from_columns([
        fits.Column(name='EVENT_ID', format='K', array=[1]),
        fits.Column(name='TIME', format='D', unit='s', array=[0.5]),
        fits.Column(name='RA', format='E', unit='deg', array=[20.0]),
        fits.Column(name='DEC', format='E', unit='deg', array=[30.0]),
        fits.Column(name='ENERGY', format='E', unit='TeV', array=[1.0]),
    ])
    hdu.header.update(
        HDUCLASS='GADF', HDUDOC=URL, HDUVERS='0.3', HDUCLAS1='EVENTS',
        MJDREFI=59000, MJDREFF=0.0, TIMEUNIT='s', TIMESYS='UTC', TIMEREF='LOCAL',
        OBS_ID=1, TSTART=0.0, TSTOP=1.0, ONTIME=1.0, LIVETIME=1.0, DEADC=1.0,
        RA_PNT=20.0, DEC_PNT=30.0, RADECSYS='ICRS',
        ORIGIN='Test', TELESCOP='Test', INSTRUME='Test', CREATOR='Test',
    )
    return hdu


@pytest.mark.parametrize('version', ['0.2', 'v0.2'])
def test_legacy_events_without_obs_mode(events, version):
    events.header['HDUVERS'] = version
    EVENTS.validate_hdu(events)


@pytest.mark.parametrize('version', ['0.3', 'v0.3'])
def test_events_require_obs_mode_in_03(events, version, caplog):
    events.header['HDUVERS'] = version
    with pytest.raises(RequiredMissing, match='OBS_MODE'):
        EVENTS.validate_hdu(events)
    EVENTS.validate_hdu(events, onerror='log')
    assert 'OBS_MODE' in caplog.text


def test_pointing_events_require_equatorial_coordinates(events):
    events.header['OBS_MODE'] = 'POINTING'
    EVENTS.validate_hdu(events)
    events.header.update(ALT_PNT=40.0, AZ_PNT=50.0)
    del events.header['RA_PNT']
    with pytest.raises(RequiredMissing, match='RA_PNT'):
        EVENTS.validate_hdu(events)


def test_drift_events_require_horizontal_coordinates(events):
    events.header.update(OBS_MODE='drift', ALT_PNT=40.0, AZ_PNT=50.0)
    del events.header['RA_PNT'], events.header['DEC_PNT']
    EVENTS.validate_hdu(events)
    del events.header['AZ_PNT']
    with pytest.raises(RequiredMissing, match='AZ_PNT'):
        EVENTS.validate_hdu(events)


def test_events_check_optional_gammaness_type(events):
    events.header['OBS_MODE'] = 'POINTING'
    score = fits.Column(name='GAMMANESS', format='E', array=[0.5])
    hdu = fits.BinTableHDU.from_columns(events.columns + score, header=events.header)
    EVENTS.validate_hdu(hdu)

    score = fits.Column(name='GAMMANESS', format='A', array=['x'])
    hdu = fits.BinTableHDU.from_columns(events.columns + score, header=events.header)
    with pytest.raises(WrongType):
        EVENTS.validate_hdu(hdu)


def test_gti_time_reference_by_version():
    hdu = fits.BinTableHDU.from_columns([
        fits.Column(name='START', format='D', unit='s', array=[0.0]),
        fits.Column(name='STOP', format='D', unit='s', array=[1.0]),
    ])
    hdu.header.update(
        HDUCLASS='GADF', HDUDOC=URL, HDUVERS='0.3', HDUCLAS1='GTI',
        MJDREFI=59000, MJDREFF=0.0, TIMEUNIT='s', TIMESYS='UTC', TIMEREF='TOPOCENTER',
    )
    GTI.validate_hdu(hdu)
    del hdu.header['MJDREFI']
    with pytest.raises(RequiredMissing, match='MJDREFI'):
        GTI.validate_hdu(hdu)
    hdu.header['MJDREFI'] = 59000
    hdu.header['HDUVERS'] = '0.2'
    with pytest.raises(WrongValue, match='TIMEREF'):
        GTI.validate_hdu(hdu)
    hdu.header['TIMEREF'] = 'LOCAL'
    GTI.validate_hdu(hdu)
    hdu.header['HDUVERS'] = '0.4'
    with pytest.raises(WrongValue, match='HDUVERS'):
        GTI.validate_hdu(hdu)


def test_background_fovalign_defaults_in_03():
    columns = [
        fits.Column(name=f'{axis}_{edge}', format='2D', unit=unit, array=[[1.0, 2.0]])
        for axis, unit in [('ENERG', 'TeV'), ('DETX', 'deg'), ('DETY', 'deg')]
        for edge in ['LO', 'HI']
    ]
    columns.append(fits.Column(
        name='BKG', format='8D', dim='(2,2,2)', unit='MeV-1 s-1 sr-1', array=[[1.0] * 8],
    ))
    hdu = fits.BinTableHDU.from_columns(columns)
    hdu.header.update(
        HDUCLASS='GADF', HDUDOC=URL, HDUVERS='0.3', HDUCLAS1='RESPONSE',
        HDUCLAS2='BKG', HDUCLAS3='FULL-ENCLOSURE', HDUCLAS4='BKG_3D',
    )
    BKG_3D.validate_hdu(hdu)
    hdu.header['HDUVERS'] = '0.2'
    with pytest.raises(RequiredMissing, match='FOVALIGN'):
        BKG_3D.validate_hdu(hdu)
    hdu.header['FOVALIGN'] = 'ALTAZ'
    BKG_3D.validate_hdu(hdu)
