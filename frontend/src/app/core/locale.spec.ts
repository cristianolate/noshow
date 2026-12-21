import { DatePipe } from '@angular/common';
import { LOCALE_ID } from '@angular/core';
import { TestBed } from '@angular/core/testing';

import { environment } from '../../environments/environment';

import { LOCALE_APP, registrarLocale } from './locale';

describe('locale es-CL', () => {
  beforeEach(() => {
    registrarLocale();
    TestBed.configureTestingModule({ providers: [DatePipe, { provide: LOCALE_ID, useValue: LOCALE_APP }] });
  });

  it('formatea fecha dd-MM-yyyy y hora HH:mm', () => {
    const pipe = TestBed.inject(DatePipe);
    const f = new Date(2026, 11, 16, 9, 5);
    expect(pipe.transform(f, 'dd-MM-yyyy')).toBe('16-12-2026');
    expect(pipe.transform(f, 'HH:mm')).toBe('09:05');
  });

  it('usa nombres de mes en español', () => {
    const pipe = TestBed.inject(DatePipe);
    expect(pipe.transform(new Date(2026, 11, 16), 'MMMM')).toBe('diciembre');
  });

  it('environment de desarrollo usa mock y /api', () => {
    expect(environment.useMock).toBe(true);
    expect(environment.apiBaseUrl).toBe('/api');
  });
});
